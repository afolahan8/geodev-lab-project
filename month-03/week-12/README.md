# Week 12: rasters with Rasterio

All scripts run from the repository's top folder, for example `uv run month-03/week-12/inspect_raster.py`. The rasters themselves stay on my laptop (`.gitignore` excludes `.tif`); [data-notes.md](../../data-notes.md) says exactly what each one is and where it came from.

**My scene:** Landsat 9 Collection 2 Level-2, `LC09_L2SP_191055_20260128_20260129_02_T1` (path 191, row 055), **acquired 28 January 2026**, **land cloud cover 5.25%**, downloaded from USGS EarthExplorer. **My DEM:** SRTM 1 Arc-Second Global, tile `n06_e003_1arc_v3` (EarthExplorer).

## Guided practical (Ibadan North teaching data)

| Script | Result |
|---|---|
| [inspect_raster.py](inspect_raster.py) | DEM is 241 × 315 cells, 1 band, float32, EPSG:32631, 30 m pixels, nodata −9999 |
| [read_values.py](read_values.py) | Plain minimum −9999 (the nodata trap); with `masked=True`: 138.9 to 302.3 m, mean 228.2 m, 1,446 nodata cells |
| [pixel_coords.py](pixel_coords.py) | Centre of the top-left pixel (596817.3, 824996.3); point (600000, 820000) is row 167, column 106 |
| [sample_points.py](sample_points.py) | Elevation at each clinic, e.g. Clinic 0 at 258.1 m |
| [ndvi.py](ndvi.py) | NDVI from 0.0 to 0.905, mean 0.533; saved `data/processed/ndvi.tif` |
| [plot_raster.py](plot_raster.py) | [ndvi_map.png](ndvi_map.png) |
| [clip_raster.py](clip_raster.py) | DEM clipped from 241 × 315 to 222 × 296 pixels |
| [zonal_stats.py](zonal_stats.py) | Mean elevation per ward, from 164.5 m (Samonda) to 273.9 m (Sabo) |
| [reproject_raster.py](reproject_raster.py) | DEM reprojected to EPSG:4326, pixel size about 0.00027° |

## Challenge (my Alimosho data)

| Script | What it does | Result |
|---|---|---|
| [my_inspect.py](my_inspect.py) | Inspection checklist for my SRTM tile and my Landsat red band, plus the width × resolution check and a coverage check | SRTM: 3,601 × 3,601 cells, int16, EPSG:4326, 0.000278° pixels, nodata −32767. Landsat B4: 7,581 × 7,721 cells, uint16, EPSG:32631, 30 m, nodata 0. **Width × resolution equals right − left for both** (1.000278° and 227,430 m), and both cover all of Alimosho |
| [my_index.py](my_index.py) | NDVI from bands 4 and 5 of my scene, cut to Alimosho; saved to `data/processed/alimosho_ndvi.tif` | 200,241 valid cells; **NDVI 0.032 to 1.0, mean 0.272**. 44.4% bare, roads or roofs (0–0.2), 42.7% sparse vegetation (0.2–0.5), 12.9% dense vegetation (above 0.5) |
| [my_zonal.py](my_zonal.py) | Mean NDVI and mean elevation per polygon of my 1 km grid (from Week 11), saved as [my_zonal_by_cell.csv](my_zonal_by_cell.csv) | 223 cells summarised (221 with NDVI) |
| [my_map.py](my_map.py) | Plots my NDVI with a colour bar, the LGA boundary and paved roads | [my_map.png](my_map.png) |

![NDVI of Alimosho LGA, Landsat 9, 28 January 2026](my_map.png)

**What the zonal results suggest:** among cells with settlements, those where **half or more of the settlements are more than 500 m from a paved road** have a higher mean NDVI (**0.328** against 0.231) and lie lower (**15.8 m** against 30.2 m mean elevation) than the rest. So, on average, the road-access gaps sit in the greener, lower-lying, less built-up parts of Alimosho rather than in its dense core, although the ten worst cells are themselves fairly built up (mean NDVI 0.19 to 0.26). This is an association across 210 cells, not proof of cause: lower, wetter ground may simply have been built on later, with fewer paved roads.

**A fix I had to make:** my first NDVI run gave a maximum of 3.57, which is impossible (NDVI lies between −1 and 1). A few cells had stored values below USGS's valid range (7,273 to 43,636), so their reflectance came out negative. Keeping only cells inside that range removed 2,727 cells (1.3%) and brought the range to 0.032–1.0. Those cells show as white gaps on the map, most likely small clouds or cloud shadow.

**Limitations:** one dry-season date only; the scene's 5.25% cloud was not masked with the `QA_PIXEL` band; the SRTM tile is in degrees, which is fine for zonal means but not for slope.
