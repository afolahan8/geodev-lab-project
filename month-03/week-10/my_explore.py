import geopandas as gpd

settlements = gpd.read_file("data/processed/alimosho.gpkg", layer="settlements")

print(settlements.head())
print("Rows and columns:", settlements.shape)
print("Columns:", list(settlements.columns))
print(settlements.geom_type.value_counts())
print("CRS:", settlements.crs)
print("Bounds:", settlements.total_bounds)
print("Valid:", settlements.is_valid.sum(), "of", len(settlements))
print("Empty:", settlements.is_empty.sum())

settlements_utm = settlements.to_crs(epsg=32631)
settlements_utm["area_ha"] = settlements_utm.area / 10_000
print(settlements_utm["area_ha"].describe())
print("Total settled area (km2):", round(settlements_utm.area.sum() / 1_000_000, 2))

study_area = gpd.read_file("data/processed/alimosho.gpkg", layer="study_area")
study_area_utm = study_area.to_crs(epsg=32631)
print("Alimosho LGA area (km2):", round(study_area_utm.area.sum() / 1_000_000, 2))
