import geopandas as gpd
import matplotlib.pyplot as plt
from shapely.geometry import box

result_file = "data/processed/alimosho_week11.gpkg"
access = gpd.read_file(result_file, layer="settlement_access")  # from my_reach.py
study_area = gpd.read_file("data/processed/alimosho.gpkg", layer="study_area").to_crs(access.crs)
roads = gpd.read_file("data/processed/alimosho.gpkg", layer="paved_roads").to_crs(access.crs)

# A 1 km grid over Alimosho, cut to the LGA boundary
size = 1000
minx, miny, maxx, maxy = study_area.total_bounds
cells = []
x = minx
while x < maxx:
    y = miny
    while y < maxy:
        cells.append(box(x, y, x + size, y + size))
        y += size
    x += size
grid = gpd.GeoDataFrame({"cell_id": range(1, len(cells) + 1)}, geometry=cells, crs=access.crs)
grid = gpd.clip(grid, study_area)
grid = grid[grid.geom_type.isin(["Polygon", "MultiPolygon"])].reset_index(drop=True)
print("Grid cells inside Alimosho:", len(grid))

# Points per polygon: which cell is each settlement in?
# intersects (not within) so a point on a cell edge is still counted, then one cell per point
joined = gpd.sjoin(access, grid[["cell_id", "geometry"]], how="inner", predicate="intersects")
joined = joined[~joined.index.duplicated(keep="first")]
counts = joined.groupby("cell_id").agg(
    settlements=("settlement_id", "size"),
    beyond_500m=("distance_m", lambda d: (d > 500).sum()),
    median_distance_m=("distance_m", "median"),
).reset_index()

grid = grid.merge(counts, on="cell_id", how="left")
grid[["settlements", "beyond_500m"]] = grid[["settlements", "beyond_500m"]].fillna(0).astype(int)
print("Total counted:", grid["settlements"].sum(), "of", len(access))
print("Settlements beyond 500 m counted:", grid["beyond_500m"].sum())

# Where are the major gaps? The ten cells with the most settlements beyond 500 m
centres = grid.centroid.to_crs(epsg=4326)
grid["lon"] = centres.x.round(4)
grid["lat"] = centres.y.round(4)
top = grid.sort_values("beyond_500m", ascending=False).head(10)
top = top.assign(median_distance_m=top["median_distance_m"].round(1))
print(top[["cell_id", "settlements", "beyond_500m", "median_distance_m", "lon", "lat"]].to_string(index=False))

grid.to_file(result_file, layer="gap_grid")
print("Saved the grid to", result_file)

fig, ax = plt.subplots(figsize=(8, 8))
grid.plot(
    ax=ax, column="beyond_500m", cmap="Reds", edgecolor="white", linewidth=0.3,
    legend=True, legend_kwds={"label": "Settlements more than 500 m from a paved road", "shrink": 0.6},
)
roads.plot(ax=ax, color="#1F3B4D", linewidth=0.6)
study_area.boundary.plot(ax=ax, color="#555555", linewidth=0.8)
ax.set_title("Where the road-access gaps are: settlements per 1 km cell\nmore than 500 m from a paved road, Alimosho LGA")
ax.annotate(
    "Data: GRID3 Nigeria. EPSG:32631. Straight-line distance from a point inside each settlement "
    "to the nearest paved road; roads with no surface value not counted as paved.",
    xy=(0, -0.04), xycoords="axes fraction", fontsize=6,
)
ax.set_axis_off()
fig.savefig("month-03/week-11/gap_grid_map.png", dpi=150, bbox_inches="tight")
print("Map saved")
