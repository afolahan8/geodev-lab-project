import math

import geopandas as gpd
import rasterio

# My own rasters (kept on my laptop, not on GitHub; see data-notes.md)
rasters = {
    "SRTM DEM": "data/raw/n06_e003_1arc_v3.tif",
    "Landsat 9 red band (B4)": "data/raw/LC09_L2SP_191055_20260128_20260129_02_T1_SR_B4.TIF",
}
study_area = gpd.read_file("data/processed/alimosho.gpkg", layer="study_area")

for label, path in rasters.items():
    with rasterio.open(path) as src:
        print(f"\n{label}: {path}")
        print("Width x height:", src.width, "x", src.height)
        print("Bands:", src.count)
        print("Data type:", src.dtypes)
        print("CRS:", src.crs)
        print("Pixel size:", src.res)
        print("Bounds:", src.bounds)
        print("Nodata:", src.nodata)
        print("Transform:")
        print(src.transform)

        # Check: width x pixel width should equal right minus left (and the same for height)
        across = src.width * src.res[0]
        down = src.height * src.res[1]
        span_x = src.bounds.right - src.bounds.left
        span_y = src.bounds.top - src.bounds.bottom
        print(f"Width x resolution = {across:.6f}, right - left = {span_x:.6f}, agree: {math.isclose(across, span_x)}")
        print(f"Height x resolution = {down:.6f}, top - bottom = {span_y:.6f}, agree: {math.isclose(down, span_y)}")

        # Does the raster cover all of Alimosho?
        minx, miny, maxx, maxy = study_area.to_crs(src.crs).total_bounds
        b = src.bounds
        covers = b.left <= minx and b.bottom <= miny and b.right >= maxx and b.top >= maxy
        print("Covers all of Alimosho:", covers)
