import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

source = "data/processed/alimosho.gpkg"
study_area = gpd.read_file(source, layer="study_area").to_crs(epsg=32631)
roads = gpd.read_file(source, layer="paved_roads").to_crs(epsg=32631)
settlements = gpd.read_file(source, layer="settlements").to_crs(epsg=32631)

# Month 1 method in code: 500 m buffer around paved roads, then
# keep the parts of each settlement that lie outside the buffer
buffer = roads.buffer(500).union_all()
near = settlements.intersects(buffer)
beyond = settlements.geometry.copy()
beyond[near] = settlements.geometry[near].difference(buffer)
beyond = gpd.GeoDataFrame(geometry=beyond, crs=settlements.crs)
beyond = beyond[~beyond.is_empty]

settled_km2 = settlements.area.sum() / 1_000_000
beyond_km2 = beyond.area.sum() / 1_000_000
print("Settlements with some area beyond 500 m:", len(beyond), "of", len(settlements))
print("Settled area (km2):", round(settled_km2, 2))
print("Settled area beyond 500 m (km2):", round(beyond_km2, 2))
print("Share beyond 500 m (%):", round(100 * beyond_km2 / settled_km2, 1))

fig, ax = plt.subplots(figsize=(8, 8))
study_area.plot(ax=ax, color="#F7F7F2", edgecolor="#555555", linewidth=0.8)
settlements.plot(ax=ax, color="#C9D6DF", linewidth=0)
beyond.plot(ax=ax, color="#D1495B", linewidth=0)
roads.plot(ax=ax, color="#1F3B4D", linewidth=0.6)
ax.set_title("Settled areas more than 500 m from a paved road\nAlimosho LGA, Lagos State")
ax.legend(
    handles=[
        Patch(color="#D1495B", label="Settled area beyond 500 m"),
        Patch(color="#C9D6DF", label="Settled area within 500 m"),
        Line2D([0], [0], color="#1F3B4D", linewidth=1.2, label="Paved road"),
    ],
    loc="center left",
    bbox_to_anchor=(1.02, 0.5),
    frameon=False,
    fontsize=9,
)
ax.annotate(
    "Data: GRID3 Nigeria (boundary, roads, settlement extents). EPSG:32631. "
    "Straight-line distance; roads with no surface value not counted as paved.",
    xy=(0, -0.04), xycoords="axes fraction", fontsize=6,
)
ax.set_axis_off()

fig.savefig("month-03/week-10/my_map.png", dpi=150, bbox_inches="tight")
print("Map saved")
