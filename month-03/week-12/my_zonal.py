import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.mask import mask

# My polygons: the 1 km grid over Alimosho from Week 11, with settlement counts per cell
grid = gpd.read_file("data/processed/alimosho_week11.gpkg", layer="gap_grid")


def zonal_mean(raster_path, polygons):
    """Mean of the raster's cells inside each polygon (nodata and outside cells left out)."""
    means = []
    with rasterio.open(raster_path) as src:
        polygons = polygons.to_crs(src.crs)  # bring the vectors to the raster, not the other way round
        for geom in polygons.geometry:
            cells, _ = mask(src, [geom], crop=True, filled=False)
            means.append(float(cells.mean()) if cells.count() > 0 else np.nan)
    return means


grid["mean_ndvi"] = np.round(zonal_mean("data/processed/alimosho_ndvi.tif", grid), 3)
grid["mean_elevation_m"] = np.round(zonal_mean("data/raw/n06_e003_1arc_v3.tif", grid), 1)

table = pd.DataFrame(grid.drop(columns="geometry"))
table = table[["cell_id", "lon", "lat", "settlements", "beyond_500m", "median_distance_m", "mean_ndvi", "mean_elevation_m"]]
table.to_csv("month-03/week-12/my_zonal_by_cell.csv", index=False)
print("Cells summarised:", len(table), "| with an NDVI value:", table["mean_ndvi"].notna().sum())
print(table.sort_values("beyond_500m", ascending=False).head(10).to_string(index=False))

# What do the zonal results suggest? Compare cells that are mostly beyond 500 m with the rest
has_settlements = table[table["settlements"] > 0].copy()
has_settlements["mostly_beyond"] = has_settlements["beyond_500m"] / has_settlements["settlements"] >= 0.5
summary = has_settlements.groupby("mostly_beyond")[["mean_ndvi", "mean_elevation_m"]].mean().round(3)
summary.index = summary.index.map({True: "half or more of settlements beyond 500 m", False: "under half beyond 500 m"})
summary["cells"] = has_settlements.groupby("mostly_beyond").size().values
print(summary)
print("Saved month-03/week-12/my_zonal_by_cell.csv")
