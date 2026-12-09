import geopandas as gpd

source = "data/processed/alimosho.gpkg"
study_area = gpd.read_file(source, layer="study_area")
settlements = gpd.read_file(source, layer="settlements")
roads = gpd.read_file(source, layer="paved_roads")

# 1. What CRS are my layers in, and what unit does it use?
for name, layer in [("study_area", study_area), ("settlements", settlements), ("paved_roads", roads)]:
    print(f"{name}: {layer.crs} | unit: {layer.crs.axis_info[0].unit_name}")

# 2. Which UTM zone suits Alimosho (about 3.2 degrees east)?
utm = study_area.estimate_utm_crs()
print("Suggested UTM:", utm.name, "| EPSG:", utm.to_epsg())

# 3. The wrong way: area in square degrees (GeoPandas warns)
print("Alimosho area in square degrees (meaningless):", round(study_area.area.sum(), 6))

# 4. The right way: reproject with to_crs, then measure in metres
study_utm = study_area.to_crs(utm)
settlements_utm = settlements.to_crs(utm)
roads_utm = roads.to_crs(utm)
print("Alimosho LGA area (km2):", round(study_utm.area.sum() / 1_000_000, 2))
print("Settled area (km2):", round(settlements_utm.area.sum() / 1_000_000, 2))
print("Paved road length (km):", round(roads_utm.length.sum() / 1000, 1))

# 5. Same place, new numbers: the first corner of the boundary before and after
def first_corner(geom):
    polygon = geom if geom.geom_type == "Polygon" else geom.geoms[0]
    return polygon.exterior.coords[0]


corner = first_corner(study_area.geometry.iloc[0])
corner_utm = first_corner(study_utm.geometry.iloc[0])
print("First corner in EPSG:4326:", tuple(round(v, 6) for v in corner))
print("First corner in EPSG:32631:", tuple(round(v, 1) for v in corner_utm))
