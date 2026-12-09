import pandas as pd
import geopandas as gpd

table = pd.read_csv("data/raw/alimosho_settlement_points.csv")
print(table.head(3))
print("Rows in the table:", len(table))

points = gpd.GeoDataFrame(
    table,
    geometry=gpd.points_from_xy(table["longitude"], table["latitude"]),
    crs="EPSG:4326",
)
print(points.head(3))
print(points.crs)

study_area = gpd.read_file("data/processed/alimosho.gpkg", layer="study_area")
inside = points.within(study_area.union_all())
print("Points inside Alimosho:", inside.sum(), "of", len(points))

points.to_file("data/processed/alimosho_points.gpkg", layer="settlement_points")
print("Saved", len(points), "settlement points")
