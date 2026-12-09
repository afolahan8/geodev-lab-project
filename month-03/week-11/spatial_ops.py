import geopandas as gpd

wards = gpd.read_file("data/processed/wards.gpkg", layer="wards").to_crs(epsg=32631)
facilities = gpd.read_file("data/processed/facilities.gpkg", layer="facilities").to_crs(epsg=32631)

# Buffer: 2 km around each facility (metres, because the layers are in UTM)
reach = facilities.copy()
reach["geometry"] = facilities.buffer(2000)
print("Facilities buffered:", len(reach))

# Spatial join: which ward is each facility in?
joined = gpd.sjoin(facilities, wards[["ward_name", "geometry"]], how="inner", predicate="within")
counts = joined.groupby("ward_name").size().rename("facility_count").reset_index()

wards = wards.merge(counts, on="ward_name", how="left")
wards["facility_count"] = wards["facility_count"].fillna(0).astype(int)
print(wards[["ward_name", "facility_count"]])
print("Total counted:", wards["facility_count"].sum(), "of", len(facilities))
