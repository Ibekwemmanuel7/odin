"""Shared grid, reference rasterization, and baseline scoring for Beryl."""

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.features import rasterize
from rasterio.transform import from_origin

from flood_baseline import ndwi, read_on_grid


GRID = dict(crs="EPSG:32615", transform=from_origin(270000, 3299000, 20, 20),
            width=250, height=250)
SHAPE = (GRID["height"], GRID["width"])
UNKNOWN = 255
CATALOG = "https://planetarycomputer.microsoft.com/api"
OPTICAL = (
    "S2A_MSIL2A_20240606T170101_R026_T15RTP_20240607T004057",
    "S2A_MSIL2A_20240709T165901_R069_T15RTP_20240710T013802",
)
RADAR = (
    "S1A_IW_GRDH_1SDV_20240629T002653_20240629T002718_054531_06A2F0_rtc",
    "S1A_IW_GRDH_1SDV_20240711T002652_20240711T002717_054706_06A90A_rtc",
)


def reference_mask(path, start, end):
    """Rasterize independently observed polygons. Unlabeled and conflicting pixels are unknown."""
    labels = gpd.read_file(path)
    required = {"label", "source", "observed_at"}
    if missing := required.difference(labels.columns):
        raise ValueError(f"Reference is missing fields: {', '.join(sorted(missing))}")
    if (labels.crs is None or labels.geometry.is_empty.any() or not labels.is_valid.all()
            or not labels.geom_type.isin(["Polygon", "MultiPolygon"]).all()):
        raise ValueError("Reference requires valid, nonempty polygons with a declared CRS.")
    if not labels["label"].isin([0, 1]).all() or labels["source"].fillna("").str.strip().eq("").any():
        raise ValueError("Every polygon needs a source and a binary label, 0 or 1.")
    times = pd.to_datetime(labels["observed_at"], utc=True, errors="raise")
    if times.isna().any():
        raise ValueError("Every reference polygon needs an observation time.")
    labels = labels.loc[times.between(pd.Timestamp(start), pd.Timestamp(end))].to_crs(GRID["crs"])
    presence = []
    for value in (0, 1):
        geometry = labels.loc[labels["label"] == value, "geometry"]
        if geometry.empty:
            presence.append(np.zeros(SHAPE, dtype=bool))
        else:
            presence.append(rasterize(geometry, out_shape=SHAPE, transform=GRID["transform"],
                                      dtype="uint8").astype(bool))
    dry, flood = presence
    mask = np.full(SHAPE, UNKNOWN, dtype=np.uint8)
    mask[dry & ~flood] = 0
    mask[flood & ~dry] = 1
    return mask


def write_mask(path, mask):
    path.parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(path, "w", driver="GTiff", count=1, dtype="uint8", nodata=UNKNOWN,
                       compress="deflate", **GRID) as output:
        output.write(mask, 1)


def signed_assets(session, collection, scene, bands):
    response = session.get(f"{CATALOG}/stac/v1/collections/{collection}/items/{scene}", timeout=30)
    response.raise_for_status()
    item = response.json()
    if collection == "sentinel-2-l2a" and item["properties"]["s2:processing_baseline"] != "05.10":
        raise ValueError(f"Review radiometric calibration for {scene}")
    paths = []
    for band in bands:
        response = session.get(f"{CATALOG}/sas/v1/sign",
                               params={"href": item["assets"][band]["href"]}, timeout=30)
        response.raise_for_status()
        paths.append(response.json()["href"])
    return paths


def transition(pre, post, threshold=0):
    valid = np.isfinite(pre) & np.isfinite(post)
    return np.where(valid, (pre <= threshold) & (post > threshold), UNKNOWN).astype(np.uint8)


def optical_predictions(session):
    images = {"NDWI": [], "MNDWI": []}
    for scene in OPTICAL:
        green, nir, swir, scl = signed_assets(session, "sentinel-2-l2a", scene,
                                              ["B03", "B08", "B11", "SCL"])
        images["NDWI"].append(ndwi([green, nir, scl], GRID, -1000))
        images["MNDWI"].append(ndwi([green, swir, scl], GRID, -1000))
    return {name: transition(*pair) for name, pair in images.items()}


def radar_prediction(session):
    before, after = [read_on_grid(signed_assets(session, "sentinel-1-rtc", scene, ["vv"])[0], GRID)
                     for scene in RADAR]
    valid = np.isfinite(before) & np.isfinite(after) & (before > 0) & (after > 0)
    mask = np.full(SHAPE, UNKNOWN, dtype=np.uint8)
    pre_db, post_db = 10 * np.log10(before[valid]), 10 * np.log10(after[valid])
    # Fixed exploratory cutoffs for darkening toward open-water backscatter.
    mask[valid] = (pre_db > -17) & (post_db <= -17) & (post_db - pre_db <= -3)
    return mask


def score_predictions(reference, predictions):
    """Score on identical labeled support and measure individual coverage separately."""
    labels = np.isin(reference, [0, 1])
    shared = labels.copy()
    for prediction in predictions.values():
        if prediction.shape != reference.shape:
            raise ValueError("Prediction and reference grids must have matching shapes.")
        shared &= np.isin(prediction, [0, 1])
    rows = []
    for name, prediction in predictions.items():
        covered = int((labels & np.isin(prediction, [0, 1])).sum())
        row = dict(method=name, labeled=int(labels.sum()), covered=covered, common=int(shared.sum()),
                   positive_support=int((shared & (reference == 1)).sum()),
                   negative_support=int((shared & (reference == 0)).sum()))
        if row["positive_support"] and row["negative_support"]:
            predicted, observed = prediction[shared] == 1, reference[shared] == 1
            tp = int((predicted & observed).sum())
            fp = int((predicted & ~observed).sum())
            fn = int((~predicted & observed).sum())
            row.update(tp=tp, fp=fp, fn=fn, tn=int((~predicted & ~observed).sum()),
                       precision=tp / (tp + fp) if tp + fp else np.nan,
                       recall=tp / (tp + fn), iou=tp / (tp + fp + fn))
        rows.append(row)
    return pd.DataFrame(rows)
