# ODIN notebook review

Each stage should have a documented input with source and acquisition date, an explicit output, and a check that fails when the output is unsafe to use downstream. Restart the kernel and run the notebook top to bottom as the execution check. Split by geography and event before tuning a flood model.

| Notebook | Review finding | Acceptance check |
|---|---|---|
| 01 · Property intelligence pipeline | The framework and configuration define the use case. | Pin one study-area definition and make the imagery date, CRS, and input sources traceable from every output. |
| 03 · Hurricane Beryl dataset | Study-area definitions recur in the notebook. | Use one AOI and record event dates, scene acquisition times, and the allowed pre/post windows. |
| 04 · Download Beryl imagery | The exploratory scene inventory and preview use catalog-wide scene quality. | Rank eligible scenes using usable coverage over the actual window. Record exact item IDs, asset roles, licensing, and observed coverage. |
| 05 · Building footprints | The notebook introduces the footprint stage. | Verify source, vintage, geometry validity, CRS, and unique identifiers. Explain how newer footprints affect retrospective analysis. |
| 06 · Property inventory | The notebook defines a property schema. | Keep footprint geometries linked to stable IDs and check uniqueness and join cardinality before adding any feature. |
| 07 · Building footprints acquisition | OpenStreetMap acquisition uses Galveston County while the first validated imagery window is in Houston. | Query the same AOI or show overlap explicitly, save a dated footprint snapshot, and check for duplicate or invalid geometries. |
| 08 · Elevation features | A Windows-specific DEM path and repeated output writes prevent portable execution. | Use a declared input path, verify DEM coverage and nodata, and write a single artifact keyed by footprint ID. |
| 09 · DEM acquisition | Elevation samples are assigned to the property table by position. | Sample in the DEM's declared CRS and join by stable ID with one-to-one validation. Preserve missing values and record vertical units and datum. |
| 10 · Distance to coast | The notebook uses a constructed coastline and heuristic score. | Use a versioned authoritative shoreline and a suitable projected CRS. Describe the heuristic as a ranking until it has been evaluated against event outcomes. |
| 12 · Beryl labels | The notebook produces pre/post scene inventories. | Treat scene metadata as provenance and keep it separate from reference flood labels. |
| 13 · Flood label generation | The notebook checks Civil Air Patrol camera locations and rasterizes dated independent polygons if supplied. The verified Beryl run has all pixels unknown. | Obtain independently adjudicated polygons for both classes and document acquisition timing and spatial uncertainty. |
| 14 · Water change detection | NDWI, MNDWI, and a matched Sentinel-1 RTC VV baseline ran on the same Houston grid. Coverage and candidate counts are available. | Report accuracy on labeled common support, with both classes represented, and account for differences in acquisition timing. |
| 15 · Pre/post NDWI comparison | The revised notebook pins scene IDs and places all inputs on a shared grid before comparing observations. | Verify grid, calibration, cloud policy, temporal sensitivity, and unknown coverage. Quantify agreement with an independently labeled reference before calculating building exposure. |

The tracked property CSV contains ID and area. A spatial overlay needs the upstream building geometry. Preserve footprint-level unknown coverage and retain acquisition times when handing off any exposure table. For modeling, compare against the verified baseline using spatially separated validation blocks and a held-out event, and report precision, recall, intersection over union, and coverage. Evaluate exposure separately from flood mapping.
