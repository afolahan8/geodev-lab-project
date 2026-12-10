# Week 13: batch processing and automation

All scripts run from the repository's top folder, for example `uv run month-03/week-13/batch_convert.py`.

## Guided practical (Ibadan LGA facility files)

| File | What it is |
|---|---|
| [paths_demo.py](paths_demo.py) | Finds the six CSVs in `data/raw/lga_facilities` with `pathlib` and prints each name, stem and suffix |
| [batch_convert.py](batch_convert.py) | Converts every CSV in the folder to a GeoPackage of points in EPSG:32631, with `try`/`except`, logging, a summary and skip-if-done. Includes the Egbeda fix from Step 4 |
| [batch_summary.csv](batch_summary.csv) | Summary of the latest run |
| [batch_run.log](batch_run.log) | Every run, one after the other |

**What broke and what the log said.** The log holds three runs:
1. **First run:** five files converted (Akinyele 29, Ibadan North 28, Ibadan North-East 21, Ibadan South-West 17, Ido 10 points). Egbeda failed: `ERROR  Failed on egbeda.csv: missing columns: ['latitude', 'longitude']`. The batch still finished: `Finished 6 files in 1.6 seconds`.
2. **Run again:** the five finished files were skipped (`output already exists`) and Egbeda failed again with the same message. Running it twice was safe.
3. **After the fix:** Egbeda's headings are `facility`, `lat` and `lon` where the others use `name`, `latitude` and `longitude`. I left the raw file exactly as supplied and added a `rename` in `csv_to_points` instead: `Converted egbeda.csv: 15 points`, with the other five skipped.

The converted GeoPackages in `data/processed/lga_points/` are not committed (`.gitignore`): the summary and the log are the proof the script ran.

## Challenge: [my_batch.py](my_batch.py), clip every raster to Alimosho

A task I did by hand in Month 1 and Week 12: cutting each raster down to my study area. `my_batch.py` does it for every GeoTIFF in `data/raw/`, and for each one:
1. checks that the raster covers Alimosho, and **raises** `ValueError("does not cover Alimosho …")` if not;
2. clips it to the LGA boundary (the vector is brought to the raster's CRS);
3. counts the valid cells and their mean, minimum and maximum, in reflectance for Landsat bands (USGS scale factor, valid range only) and in metres for DEMs;
4. saves the clip to `data/processed/alimosho_clips/`, skipping files already done unless `OVERWRITE = True`.

It follows the Week 13 structure: docstring, settings in capitals, four functions with one job each (`find_rasters`, `clip_to_boundary`, `summarise`, `save_clip`), a `sorted(glob(...))` loop with `try`/`except` around each file, a summary CSV and a log, and `if __name__ == "__main__":` at the bottom.

**Result** ([my_batch_summary.csv](my_batch_summary.csv), [my_batch_run.log](my_batch_run.log)): 6 files in 0.7 seconds, 4 done and 2 failed.

| File | Status | Result |
|---|---|---|
| `LC09_…_SR_B3.TIF` (green) | done | 197,330 cells, mean reflectance 0.160 |
| `LC09_…_SR_B4.TIF` (red) | done | 200,241 cells, mean reflectance 0.179 |
| `LC09_…_SR_B5.TIF` (near infrared) | done | 202,968 cells, mean reflectance 0.287 |
| `n06_e003_1arc_v3.tif` (SRTM) | done | 193,744 cells, mean elevation 24.0 m (−6 to 69 m) |
| `deliberately_broken.tif` | **failed** | Empty file, put there on purpose |
| `dem.tif` | **failed** | The Ibadan teaching DEM, which does not cover Alimosho |

**What broke and what the log said:**
- `deliberately_broken.tif` is an empty file I added to the folder on purpose. The log says `ERROR  Failed on deliberately_broken.tif: 'data\raw\deliberately_broken.tif' not recognized as being in a supported file format.` GDAL could not read it; the `except` caught the error, recorded `failed`, and the loop moved on.
- `dem.tif` is a real raster but of the wrong place. My own check raised the error on purpose: `ERROR  Failed on dem.tif: does not cover Alimosho (raster bounds (596802.324, 815561.254, 604032.324, 825011.254) in EPSG:32631)`. Without that check the clip would have failed with a less clear message, or produced an empty file.
- The other four rasters finished, which is the point: one bad file does not stop the batch.

The rasters, the broken file and the clips stay on my laptop (`.gitignore` excludes `.tif`); [data-notes.md](../../data-notes.md) describes each raster.
