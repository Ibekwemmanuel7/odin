"""Compare two Sentinel-2 L2A observations on a common pixel grid."""

import argparse
from pathlib import Path

import numpy as np
import rasterio
from rasterio.transform import from_origin
from rasterio.vrt import WarpedVRT


def read_on_grid(path, grid):
    with rasterio.open(path) as source:
        if source.crs is None:
            raise ValueError(f"Missing CRS in {path}")
        with WarpedVRT(source, **grid, dtype="float32", nodata=np.nan) as aligned:
            return aligned.read(1)


def ndwi(paths, grid, offset):
    green, nir, classification = (read_on_grid(path, grid) for path in paths)
    # Keep vegetation, bare ground, and water. Exclude shadow and cloud classes.
    valid = np.isin(classification, [4, 5, 6]) & (green > 0) & (nir > 0)
    green += offset
    nir += offset
    denominator = green + nir
    result = np.full(green.shape, np.nan, dtype=np.float32)
    np.divide(green - nir, denominator, out=result, where=valid & (denominator > 0))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pre", nargs=3, required=True, metavar=("B03", "B08", "SCL"))
    parser.add_argument("--post", nargs=3, required=True, metavar=("B03", "B08", "SCL"))
    parser.add_argument("--pre-offset", type=float, required=True)
    parser.add_argument("--post-offset", type=float, required=True)
    parser.add_argument("--bounds", nargs=4, type=int, required=True, metavar=("W", "S", "E", "N"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    west, south, east, north = args.bounds
    resolution = 20
    if east <= west or north <= south or any(value % resolution for value in args.bounds):
        parser.error("Use ordered EPSG:32615 bounds in meters, divisible by 20.")
    if not np.isfinite([args.pre_offset, args.post_offset]).all():
        parser.error("Reflectance offsets must be finite.")
    if args.output.resolve() in {Path(path).resolve() for path in args.pre + args.post}:
        parser.error("The output must be a different file from the inputs.")

    grid = dict(
        crs="EPSG:32615",
        transform=from_origin(west, north, resolution, resolution),
        width=(east - west) // resolution,
        height=(north - south) // resolution,
    )
    before = ndwi(args.pre, grid, args.pre_offset)
    after = ndwi(args.post, grid, args.post_offset)
    change = after - before
    valid_pixels = np.count_nonzero(np.isfinite(change))
    if valid_pixels == 0:
        parser.error("No jointly valid pixels. Check scene coverage, SCL, and reflectance offsets.")

    with rasterio.open(
        args.output, "w", driver="GTiff", count=3, dtype="float32", nodata=np.nan,
        compress="deflate", **grid,
    ) as output:
        for index, (name, values) in enumerate(
            [("pre_ndwi", before), ("post_ndwi", after), ("ndwi_change", change)], start=1
        ):
            output.write(values, index)
            output.set_band_description(index, name)
    print(f"Jointly valid pixels: {valid_pixels:,}/{change.size:,} ({valid_pixels / change.size:.1%})")


if __name__ == "__main__":
    main()
