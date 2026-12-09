import geopandas as gpd
from shapely.geometry import Polygon
from shapely.validation import explain_validity

# A broken polygon on purpose: the outline crosses itself (a bow tie)
bowtie = Polygon([(0, 0), (2, 2), (0, 2), (2, 0)])
print("Valid?", bowtie.is_valid)
print("Why:", explain_validity(bowtie))

layer = gpd.GeoDataFrame({"name": ["bowtie"]}, geometry=[bowtie], crs="EPSG:32631")
print("Valid before:", layer.is_valid.all())

layer["geometry"] = layer.geometry.make_valid()
print("Valid after:", layer.is_valid.all())
print("New type:", layer.geom_type.iloc[0])
