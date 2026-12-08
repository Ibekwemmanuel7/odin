ODIN

The All-Seeing Eye of the Built Environment



ODIN is a geospatial property intelligence platform that combines satellite imagery, GIS, computer vision, machine learning, and risk analytics to assess property exposure and environmental risk.



Features

Building Detection

Property Intelligence

Flood Exposure

Vegetation Encroachment

Change Detection

Risk Scoring

Technology

Python

PyTorch

GeoPandas

Rasterio

PostgreSQL/PostGIS

Docker

MLflow

Streamlit

AWS

Project Goal

Build a modern Earth Observation AI system inspired by property intelligence and insurance risk platforms.

# Beryl flood baseline

With Python, NumPy, and Rasterio installed, run the comparison from the repository root using locally available Sentinel-2 L2A assets. Supply B03 (green), B08 (near infrared), and SCL (scene classification) for each date in that order.

```powershell
python flood_baseline.py --pre pre_B03.tif pre_B08.tif pre_SCL.tif --post post_B03.tif post_B08.tif post_SCL.tif --pre-offset 0 --post-offset 0 --bounds 300000 3260000 301000 3261000 --output beryl_ndwi.tif
```

The bounds are an example 1 km square. Choose a window covered by both scenes, use UTM zone 15N (EPSG:32615), and snap all four bounds to multiples of 20 m. Use an offset of `0` for reflectance or harmonized digital numbers with no remaining additive correction. For raw digital numbers, use the additive BOA offset from the product metadata. The command assumes that B03 and B08 share the same scale and offset within each date and that zero in either band indicates no usable data.

The three GeoTIFF bands contain pre-event NDWI, post-event NDWI, and post-minus-pre NDWI. All use a shared 20 m grid with nearest-neighbor sampling. The change band retains only pixels classified as vegetation, bare ground, or water on both dates and with valid inputs. The command reports the share of the window eligible for comparison. Positive change can guide inspection for new water. Flood attribution and building-level exposure require independent validation.
