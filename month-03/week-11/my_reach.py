import geopandas as gpd

# One point inside each settlement (from Week 10) and the paved roads, both in UTM 31N
points = gpd.read_file("data/processed/alimosho_points.gpkg", layer="settlement_points").to_crs(epsg=32631)
roads = gpd.read_file("data/processed/alimosho.gpkg", layer="paved_roads").to_crs(epsg=32631)

# Nearest join: the closest paved road to each settlement, and the distance in metres
nearest = gpd.sjoin_nearest(
    points,
    roads[["class", "geometry"]],
    how="left",
    distance_col="distance_m",
)
# A settlement exactly as close to two roads appears twice; keep one row per settlement
nearest = nearest[~nearest.index.duplicated(keep="first")]
nearest = nearest.rename(columns={"class": "nearest_road_class"})
print("Settlements measured:", len(nearest), "of", len(points))

print(nearest["distance_m"].describe().round(1))
beyond = nearest["distance_m"] > 500
print("More than 500 m from a paved road:", beyond.sum(), f"({beyond.mean() * 100:.1f}%)")
print("More than 1 km from a paved road:", (nearest["distance_m"] > 1000).sum())
print(nearest.groupby("nearest_road_class")["distance_m"].agg(["count", "median"]).round(1))

access = nearest[["settlement_id", "area_ha", "nearest_road_class", "distance_m", "geometry"]].copy()
access["distance_m"] = access["distance_m"].round(1)
access.to_file("data/processed/alimosho_week11.gpkg", layer="settlement_access")
print("Saved", len(access), "settlements to data/processed/alimosho_week11.gpkg")
