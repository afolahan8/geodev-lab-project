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
