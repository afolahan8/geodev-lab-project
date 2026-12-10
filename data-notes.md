# Data notes

**Project CRS for measuring: EPSG:32631 (WGS 84 / UTM zone 31N).** Alimosho LGA is at about 3.2° E, inside UTM zone 31N (0° to 6° E). The source layers are stored in EPSG:4326; every area, length, buffer and distance is measured after reprojecting to EPSG:32631.

Detailed notes from Month 1:
- [Week 2: what I downloaded](docs/week_2_data_notes.md)
- [Week 3: preparation and quality checks](docs/week_3_data-notes.md)

## Rasters (Week 12, kept on my laptop, not on GitHub)

`.gitignore` excludes `.tif` files, so these stay in `data/raw/` locally. To reproduce the Week 12 challenge, download the same files from USGS EarthExplorer (free account) and put them in `data/raw/`.

| File | Product | Details |
|---|---|---|
| `LC09_L2SP_191055_20260128_20260129_02_T1_SR_B3.TIF` | Landsat 9 OLI/TIRS Collection 2 Level-2, surface reflectance, band 3 (green) | Path 191, row 055. Acquired 28 January 2026, processed 29 January 2026, Tier 1. Land cloud cover 5.25%. 30 m, EPSG:32631. Downloaded 10 December 2026 from EarthExplorer |
| `LC09_L2SP_191055_20260128_20260129_02_T1_SR_B4.TIF` | Same scene, band 4 (red) | 7,581 × 7,721 cells, uint16, nodata 0 |
| `LC09_L2SP_191055_20260128_20260129_02_T1_SR_B5.TIF` | Same scene, band 5 (near infrared) | As B4 |
| `n06_e003_1arc_v3.tif` | SRTM 1 Arc-Second Global, version 3 (entity ID `SRTM1N06E003V3`) | Covers 6° to 7° N, 3° to 4° E. 3,601 × 3,601 cells, int16, EPSG:4326, about 30 m (0.000278°), nodata −32767. Downloaded 10 December 2026 from EarthExplorer |

Search used on EarthExplorer: a polygon around Alimosho (6.46° to 6.69° N, 3.18° to 3.33° E); dates 1 December 2025 to 28 February 2026; land cloud cover below 10%. One Landsat scene matched.

Outputs written from these (also not on GitHub): `data/processed/alimosho_ndvi.tif` (NDVI cut to Alimosho), plus the teaching outputs `ndvi.tif`, `dem_ibadan_north.tif` and `dem_wgs84.tif`.

## Inputs of the Month 3 pipeline (Week 14)

`month-03/week-14/pipeline.py` reads these six inputs. The settings block at the top of the script names each one.

| Input | Source | How it was made | On GitHub? |
|---|---|---|---|
| `data/processed/alimosho.gpkg`, layer `study_area` | GRID3 Nigeria, Operational LGA Boundaries (Sep 2025), national GeoPackage `NGA_LGA_Boundaries_2_*.gpkg` | `month-03/week-10/prepare_alimosho.py` keeps the row where `lganame` is Alimosho | Yes |
| `data/processed/alimosho.gpkg`, layer `paved_roads` | GRID3 Nigeria, Roads v1.0 (March 2025), national GeoPackage `GRID3_NGA_roads_*.gpkg` (about 2.1 GB) | Same script: roads touching the boundary with `road_surface` = `paved` (1,712) | Yes |
| `data/processed/alimosho.gpkg`, layer `settlements` | GRID3 Nigeria, Settlement Extents v4.1, national GeoPackage `GRID3_NGA_settlement_extents_v4_1_*.gpkg` (about 2 GB) | Same script: clipped to the boundary and numbered `settlement_id` 1 to 8,313. The pipeline reads only its attribute table (`settlement_id`, `building_count`) | Yes |
| `data/raw/alimosho_settlement_points.csv` | Made from the settlement extents | Same script: one point inside each settlement (`representative_point`), with `longitude` and `latitude` in EPSG:4326 | Yes |
| `data/raw/n06_e003_1arc_v3.tif` | USGS EarthExplorer, SRTM 1 Arc-Second Global v3 | Downloaded as is (see the raster table above) | No (`.tif`) |
| `data/processed/alimosho_ndvi.tif` | USGS EarthExplorer, Landsat 9 C2 L2 bands 4 and 5, 28 January 2026 | `month-03/week-12/my_index.py`: cut to Alimosho, USGS scale factor, valid range 7273 to 43636 only | No (`.tif`) |

The national GRID3 files sit outside the repository (in `../raw/`) because they are far too big for GitHub. `prepare_alimosho.py` only needs to be run again if the national files change.

Pipeline outputs, in `month-03/week-14/outputs/` (committed):
- `cell_indicators.gpkg`
- `cell_indicators.csv`
- `road_access_map.png`
- `pipeline.log`
