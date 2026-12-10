"""Clip every raster in a folder to Alimosho LGA and summarise it.

Run from the root of your repository:
    uv run month-03/week-13/my_batch.py

For each GeoTIFF in INPUT_FOLDER the script checks that the raster covers
Alimosho, clips it to the LGA boundary, saves the clip, and records how many
valid cells it holds with their mean, minimum and maximum. A raster that is
unreadable, or does not cover Alimosho, is logged as failed and the batch
carries on. The rasters stay off GitHub; the summary CSV and the log are the
record of each run.
"""
import logging
import time
from pathlib import Path

import geopandas as gpd
import pandas as pd
import rasterio
from rasterio.mask import mask

# Settings: change these to run the script on another folder or area
INPUT_FOLDER = Path("data/raw")
OUTPUT_FOLDER = Path("data/processed/alimosho_clips")
BOUNDARY_FILE = Path("data/processed/alimosho.gpkg")
BOUNDARY_LAYER = "study_area"
SUMMARY_FILE = Path("month-03/week-13/my_batch_summary.csv")
LOG_FILE = Path("month-03/week-13/my_batch_run.log")
OVERWRITE = False

# Landsat Collection 2 Level-2 surface reflectance: valid stored values, scale and offset (USGS)
LANDSAT_VALID = (7273, 43636)
LANDSAT_SCALE = 0.0000275
LANDSAT_OFFSET = -0.2

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)s  %(message)s",
    handlers=[logging.FileHandler(LOG_FILE), logging.StreamHandler()],
)
logging.getLogger("pyogrio").setLevel(logging.WARNING)


def find_rasters(folder):
    """List the GeoTIFFs in a folder, sorted so every computer gets the same order."""
    return sorted(path for path in folder.glob("*") if path.suffix.lower() in {".tif", ".tiff"})


def clip_to_boundary(raster_path, boundary):
    """Clip one raster to the boundary; return the clipped cells (masked) and the new profile."""
    with rasterio.open(raster_path) as src:
        area = boundary.to_crs(src.crs)  # bring the vector to the raster's CRS
        minx, miny, maxx, maxy = area.total_bounds
        b = src.bounds
        if not (b.left <= minx and b.bottom <= miny and b.right >= maxx and b.top >= maxy):
            raise ValueError(
                f"does not cover Alimosho (raster bounds {tuple(round(v, 3) for v in b)} in {src.crs})"
            )
        clipped, transform = mask(src, area.geometry, crop=True, filled=False)
        profile = src.profile
    profile.update(height=clipped.shape[1], width=clipped.shape[2], transform=transform)
    if profile.get("nodata") is None:
        profile.update(nodata=0)
    return clipped, profile


def summarise(cells, raster_path):
    """Count the valid cells and give their mean, minimum and maximum, in real units where known."""
    values = cells.compressed().astype("float64")
    name = raster_path.name.upper()
    if "_SR_B" in name:  # a Landsat surface reflectance band
        low, high = LANDSAT_VALID
        values = values[(values >= low) & (values <= high)] * LANDSAT_SCALE + LANDSAT_OFFSET
        unit = "reflectance"
    elif "DEM" in name or "ARC" in name:  # an elevation model
        unit = "metres"
    else:
        unit = "stored value"
    if values.size == 0:
        raise ValueError("no valid cells inside Alimosho")
    return {
        "unit": unit,
        "valid_cells": int(values.size),
        "mean": round(float(values.mean()), 3),
        "min": round(float(values.min()), 3),
        "max": round(float(values.max()), 3),
    }


def save_clip(clipped, profile, out_path):
    """Write the clipped raster to a GeoTIFF."""
    with rasterio.open(out_path, "w", **profile) as dst:
        dst.write(clipped.filled(profile["nodata"]))


def process_one(raster_path, boundary):
    out_path = OUTPUT_FOLDER / f"{raster_path.stem}_alimosho.tif"
    if out_path.exists() and not OVERWRITE:
        logging.info("Skipping %s, output already exists", raster_path.name)
        return {"file": raster_path.name, "status": "skipped"}
    clipped, profile = clip_to_boundary(raster_path, boundary)
    stats = summarise(clipped[0], raster_path)
    save_clip(clipped, profile, out_path)
    logging.info(
        "Clipped %s: %d valid cells, mean %.3f %s",
        raster_path.name, stats["valid_cells"], stats["mean"], stats["unit"],
    )
    return {"file": raster_path.name, "status": "done", "crs": str(profile["crs"]), **stats}


def main():
    start = time.perf_counter()
    OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)
    boundary = gpd.read_file(BOUNDARY_FILE, layer=BOUNDARY_LAYER)
    rasters = find_rasters(INPUT_FOLDER)
    logging.info("Found %d rasters in %s", len(rasters), INPUT_FOLDER)
    results = []
    for raster_path in rasters:
        try:
            results.append(process_one(raster_path, boundary))
        except Exception as error:
            logging.error("Failed on %s: %s", raster_path.name, error)
            results.append({"file": raster_path.name, "status": "failed", "error": str(error)})
    columns = ["file", "status", "crs", "unit", "valid_cells", "mean", "min", "max", "error"]
    summary = pd.DataFrame(results).reindex(columns=columns)
    summary["valid_cells"] = summary["valid_cells"].astype("Int64")
    summary.to_csv(SUMMARY_FILE, index=False)
    elapsed = time.perf_counter() - start
    logging.info("Finished %d files in %.1f seconds", len(results), elapsed)
    print(summary.drop(columns="error").to_string(index=False))


if __name__ == "__main__":
    main()
