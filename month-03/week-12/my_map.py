import geopandas as gpd
import matplotlib.pyplot as plt
import rasterio
from rasterio.plot import plotting_extent

with rasterio.open("data/processed/alimosho_ndvi.tif") as src:
    ndvi = src.read(1, masked=True)
    extent = plotting_extent(src)
    crs = src.crs

study_area = gpd.read_file("data/processed/alimosho.gpkg", layer="study_area").to_crs(crs)
roads = gpd.read_file("data/processed/alimosho.gpkg", layer="paved_roads").to_crs(crs)

fig, ax = plt.subplots(figsize=(8, 8))
image = ax.imshow(ndvi, cmap="RdYlGn", vmin=-0.2, vmax=0.9, extent=extent)
roads.plot(ax=ax, color="#1F3B4D", linewidth=0.5)
study_area.boundary.plot(ax=ax, color="#333333", linewidth=0.9)
fig.colorbar(image, ax=ax, label="NDVI", shrink=0.6)
ax.set_title("Vegetation index (NDVI), Alimosho LGA\nLandsat 9, 28 January 2026")
ax.annotate(
    "Data: USGS Landsat 9 Collection 2 Level-2 (LC09_L2SP_191055_20260128), land cloud cover 5.25%; "
    "GRID3 Nigeria boundary and paved roads. EPSG:32631.",
    xy=(0, -0.04), xycoords="axes fraction", fontsize=6,
)
ax.set_axis_off()
fig.savefig("month-03/week-12/my_map.png", dpi=150, bbox_inches="tight")
print("Saved my_map.png")
