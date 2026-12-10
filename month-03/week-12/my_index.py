import geopandas as gpd
import numpy as np
import rasterio
from rasterio.mask import mask

folder = "data/raw/"
scene = "LC09_L2SP_191055_20260128_20260129_02_T1"  # Landsat 9, 28 January 2026, land cloud cover 5.25%

# Cut both bands to Alimosho first, so the output is small and only my area is summarised
with rasterio.open(folder + scene + "_SR_B4.TIF") as src:
    study_area = gpd.read_file("data/processed/alimosho.gpkg", layer="study_area").to_crs(src.crs)
    red_cut, cut_transform = mask(src, study_area.geometry, crop=True)
    profile = src.profile

with rasterio.open(folder + scene + "_SR_B5.TIF") as src:
    nir_cut, _ = mask(src, study_area.geometry, crop=True)

red_raw = red_cut[0].astype("float32")
nir_raw = nir_cut[0].astype("float32")
print("Cut to Alimosho:", red_raw.shape[1], "x", red_raw.shape[0], "pixels")

# 0 is Landsat's fill value, and mask() also sets cells outside Alimosho to 0.
# USGS also gives a valid range for these bands, 7273 to 43636 (reflectance 0 to 1):
# a cell outside it has a negative or impossible reflectance, which pushes NDVI outside -1 to 1.
inside = (red_raw > 0) & (nir_raw > 0)
valid = inside & (red_raw >= 7273) & (red_raw <= 43636) & (nir_raw >= 7273) & (nir_raw <= 43636)
print("Cells outside the valid range, left out:", int((inside & ~valid).sum()))

# USGS Collection 2 Level-2 scale factor and offset
red = red_raw * 0.0000275 - 0.2
nir = nir_raw * 0.0000275 - 0.2

ndvi = np.full(red.shape, -9999, dtype="float32")
total = nir + red
ok = valid & (total != 0)
ndvi[ok] = (nir[ok] - red[ok]) / total[ok]
print("Valid cells:", int(ok.sum()))
print("NDVI range:", round(float(ndvi[ok].min()), 3), "to", round(float(ndvi[ok].max()), 3))
print("Mean NDVI:", round(float(ndvi[ok].mean()), 3))
for low, high, label in [(-1, 0, "water or cloud"), (0, 0.2, "bare, roads, roofs"), (0.2, 0.5, "sparse vegetation"), (0.5, 1.01, "dense vegetation")]:
    share = ((ndvi[ok] >= low) & (ndvi[ok] < high)).mean() * 100
    print(f"  {label} ({low} to {min(high, 1)}): {share:.1f}%")

profile.update(dtype="float32", nodata=-9999, count=1,
               height=ndvi.shape[0], width=ndvi.shape[1], transform=cut_transform)
with rasterio.open("data/processed/alimosho_ndvi.tif", "w", **profile) as dst:
    dst.write(ndvi, 1)
print("Saved data/processed/alimosho_ndvi.tif")
