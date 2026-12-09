import pandas as pd
import geopandas as gpd

# The paved roads I cut out in Python, and the table I exported from QGIS in Month 1
roads = gpd.read_file("data/processed/alimosho.gpkg", layer="paved_roads")
month1 = pd.read_csv("docs/paved_roads.csv")
month1 = month1[["id", "speed_estimate", "length"]]
month1 = month1.rename(columns={"speed_estimate": "m1_speed", "length": "m1_length"})

print("Paved roads in the Python layer:", len(roads))
print("Paved roads in my Month 1 CSV:", len(month1))
print("Duplicate ids in the CSV:", month1["id"].duplicated().sum())

first_try = roads.merge(month1, on="id", how="left")
matched = first_try["m1_length"].notna().sum()
print("Matched on first try:", matched, "of", len(roads))


def clean_id(value):
    return str(value).strip().lower()


roads["join_key"] = roads["id"].apply(clean_id)
month1["join_key"] = month1["id"].apply(clean_id)

joined = roads.merge(month1.drop(columns="id"), on="join_key", how="left")
matched = joined["m1_length"].notna().sum()
print("Matched after cleaning:", matched, "of", len(roads))

only_in_layer = joined["m1_length"].isna().sum()
only_in_csv = (~month1["join_key"].isin(roads["join_key"])).sum()
print("In the Python layer but not the CSV:", only_in_layer)
print("In the CSV but not the Python layer:", only_in_csv)

same_speed = (joined["speed_estimate"] == joined["m1_speed"]).sum()
print("Speed estimate agrees for", same_speed, "of", matched, "matched roads")
print(joined[["id", "class", "speed_estimate", "m1_speed"]].head())
