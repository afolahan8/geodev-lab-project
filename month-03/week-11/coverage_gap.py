import geopandas as gpd

wards = gpd.read_file("data/processed/wards.gpkg", layer="wards").to_crs(epsg=32631)
facilities = gpd.read_file("data/processed/facilities.gpkg", layer="facilities").to_crs(epsg=32631)
wards["area_km2"] = wards.area / 1_000_000

# Everywhere within 2 km of any facility, as one shape
reach = facilities[["geometry"]].copy()
reach["geometry"] = reach.buffer(2000)
reach = reach.dissolve()

# What is left of each ward outside that reach
uncovered = gpd.overlay(wards, reach, how="difference")
uncovered["uncovered_km2"] = uncovered.area / 1_000_000
gaps = uncovered[["ward_name", "uncovered_km2"]]

# Fully covered wards drop out of the overlay, so merge back and fill with 0
result = wards.merge(gaps, on="ward_name", how="left")
result["uncovered_km2"] = result["uncovered_km2"].fillna(0)
result["uncovered_pct"] = (result["uncovered_km2"] / result["area_km2"] * 100).round(1)
print(result[["ward_name", "area_km2", "uncovered_km2", "uncovered_pct"]].round(2))
