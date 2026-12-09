import geopandas as gpd
from shapely.validation import explain_validity

source = "data/processed/alimosho.gpkg"

for name in ["study_area", "paved_roads", "settlements"]:
    layer = gpd.read_file(source, layer=name)
    invalid = ~layer.is_valid
    print(f"\n{name}: {len(layer)} features")
    print("  Geometry types:", layer.geom_type.value_counts().to_dict())
    print("  Invalid:", invalid.sum(), "| Empty:", layer.is_empty.sum(), "| Missing:", layer.geometry.isna().sum())

    if invalid.any():
        reasons = layer.geometry[invalid].apply(explain_validity)
        print("  Reasons:", reasons.str.split("[").str[0].value_counts().to_dict())
        fixed = layer.copy()
        fixed["geometry"] = fixed.geometry.make_valid()
        print("  Invalid after make_valid:", (~fixed.is_valid).sum())
    else:
        print("  Nothing to fix.")
