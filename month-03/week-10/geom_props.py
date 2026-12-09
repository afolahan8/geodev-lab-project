import geopandas as gpd

wards = gpd.read_file("data/processed/wards.gpkg", layer="wards")

print(wards.geom_type.value_counts())
print("Valid:", wards.is_valid.sum(), "of", len(wards))
print("Empty:", wards.is_empty.sum())

wards_utm =wards.to_crs(epsg=32631)
wards_utm["area_km2"]= wards_utm.area / 1_000_000
print(wards_utm[["ward_name", "area_km2"]].sort_values("area_km2", ascending=False))
print("Total area (km2):", round(wards_utm["area_km2"].sum(), 2))
