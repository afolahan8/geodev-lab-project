"""Cut small Alimosho LGA layers out of the national GRID3 downloads.

The national files (about 2 GB each) sit outside this repository in ../raw
because they are far too big for GitHub. This script keeps only Alimosho and
saves small copies in data/, which the my_*.py challenge scripts read.
Run it from the repository's top folder.
"""
from pathlib import Path

import geopandas as gpd

RAW = Path("..") / "raw"
OUT_GPKG = "data/processed/alimosho.gpkg"
OUT_CSV = "data/raw/alimosho_settlement_points.csv"


def find(pattern):
    matches = sorted(RAW.glob(pattern))
    if not matches:
        raise FileNotFoundError(f"No file matching {pattern} in {RAW.resolve()}")
    return matches[0]


def read_inside(path, area):
    """Read only the features whose bounding box overlaps the study area."""
    file_crs = gpd.read_file(path, rows=1).crs
    bbox = tuple(area.to_crs(file_crs).total_bounds)
    layer = gpd.read_file(path, bbox=bbox)
    return layer.to_crs(area.crs)


# 1. Study area: Alimosho LGA from the GRID3 LGA boundaries
lgas = gpd.read_file(find("NGA_LGA_Boundaries*.gpkg"))
study_area = lgas[lgas["lganame"].str.strip().str.upper() == "ALIMOSHO"]
study_area = study_area[["lganame", "lgacode", "statename", "geometry"]]
print("Study area features:", len(study_area), "| CRS:", study_area.crs)
boundary = study_area.union_all()

# 2. Paved roads that touch Alimosho (kept whole, like Extract by location)
roads = read_inside(find("GRID3_NGA_roads*.gpkg"), study_area)
roads = roads[roads.intersects(boundary)]
print("Roads touching Alimosho:", len(roads))
surface = roads["road_surface"].fillna("").str.strip().str.lower()
paved_roads = roads[surface == "paved"]
print("Paved roads:", len(paved_roads))

# 3. Settlement extents clipped to the Alimosho boundary
settlements = read_inside(find("GRID3_NGA_settlement_extents*.gpkg"), study_area)
settlements = gpd.clip(settlements, study_area)
settlements = settlements[settlements.geom_type.isin(["Polygon", "MultiPolygon"])]
settlements = settlements.reset_index(drop=True)
settlements.insert(0, "settlement_id", range(1, len(settlements) + 1))
print("Settlement extents in Alimosho:", len(settlements))

study_area.to_file(OUT_GPKG, layer="study_area")
paved_roads.to_file(OUT_GPKG, layer="paved_roads")
settlements.to_file(OUT_GPKG, layer="settlements")
print("Saved study_area, paved_roads and settlements to", OUT_GPKG)

# 4. A plain table of one point per settlement (a point inside each shape),
#    used by my_points.py to practise turning a CSV into a point layer
settlements_utm = settlements.to_crs(epsg=32631)
inner = settlements_utm.representative_point().to_crs(epsg=4326)
table = settlements[["settlement_id"]].copy()
table["area_ha"] = (settlements_utm.area / 10_000).round(3)
table["longitude"] = inner.x.round(6)
table["latitude"] = inner.y.round(6)
table.to_csv(OUT_CSV, index=False)
print("Saved", len(table), "rows to", OUT_CSV)
