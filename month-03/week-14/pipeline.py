"""Month 3 pipeline: paved-road access in Alimosho LGA, from raw data to a 1 km cell dataset.

The question: which parts of Alimosho LGA, Lagos State, have the most settlements
and buildings more than 500 m from a paved road?

Run from the root of the repository:
    uv run month-03/week-14/pipeline.py
"""
import logging
import time
from pathlib import Path

import matplotlib.pyplot as plt

import access_tools as at

# --------- settings: the only part you edit for your own project ---------
VECTORS = Path("data/processed/alimosho.gpkg")  # from month-03/week-10/prepare_alimosho.py
AREA_LAYER = "study_area"                        # the LGA boundary
ROADS_LAYER = "paved_roads"                      # roads whose surface is recorded as paved
TABLE_LAYER = "settlements"                      # GRID3 settlement attributes, read as a table
SETTLEMENTS_CSV = Path("data/raw/alimosho_settlement_points.csv")
ID_COL = "settlement_id"                         # join key shared by the CSV and the table
COUNT_COL = "building_count"                     # what the table adds to each settlement
DEM = Path("data/raw/n06_e003_1arc_v3.tif")      # SRTM 1 arc-second tile
NDVI = Path("data/processed/alimosho_ndvi.tif")  # from month-03/week-12/my_index.py
WORKING_CRS = "EPSG:32631"
CELL_M = 1000
REACH_M = 500
OUT_DIR = Path("month-03/week-14/outputs")
# -------------------------------------------------------------------------

BEYOND = f"beyond_{REACH_M}m"  # tag used in column names, e.g. bldg_beyond_500m

OUT_DIR.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[
        logging.FileHandler(OUT_DIR / "pipeline.log", mode="w"),
        logging.StreamHandler(),
    ],
)
logging.getLogger("pyogrio").setLevel(logging.WARNING)
log = logging.getLogger("pipeline")


def load():
    """Read every input and report how many rows each one has."""
    area = at.load_layer(VECTORS, AREA_LAYER)
    roads = at.load_layer(VECTORS, ROADS_LAYER)
    points = at.load_points_from_csv(SETTLEMENTS_CSV)
    table = at.load_table(VECTORS, [ID_COL, COUNT_COL], layer=TABLE_LAYER)
    log.info("Loaded %d boundary, %d paved roads, %d settlement points, %d building-count rows",
             len(area), len(roads), len(points), len(table))
    return area, roads, points, table


def prepare(area, roads, points):
    """Put every vector layer in the working CRS with valid geometry."""
    area = at.prepare(area, WORKING_CRS)
    roads = at.prepare(roads, WORKING_CRS)
    points = at.prepare(points, WORKING_CRS)
    log.info("Reprojected everything to %s", WORKING_CRS)
    return area, roads, points


def analyse(area, roads, points, table):
    """Give each settlement its buildings and road distance, then add one cell indicator at a time."""
    # The table join: building counts onto the settlement points, by settlement ID.
    # validate= stops the run if the table lists the same settlement twice.
    points["join_key"] = points[ID_COL].apply(at.clean_name)
    table["join_key"] = table[ID_COL].apply(at.clean_name)
    points = points.merge(table[["join_key", COUNT_COL]], on="join_key",
                          how="left", validate="many_to_one")
    matched = points[COUNT_COL].notna().sum()
    if matched < len(points):
        log.warning("Building counts matched only %d of %d settlements",
                    matched, len(points))
    points = points.drop(columns="join_key")

    # Straight-line distance from a point inside each settlement to the nearest paved road
    points = at.nearest_distance_m(points, roads, "road_m")
    far = points[points["road_m"] > REACH_M]

    # The polygons: square cells cut to the LGA. "intersects" (not "within") so a settlement
    # exactly on a cell edge is still counted, and points_in_polygons keeps one cell per point.
    cells = at.make_grid(area, CELL_M)
    cells["area_km2"] = (cells.area / 1_000_000).round(3)
    cells = at.count_points(cells, points, "cell_id", "settlements", predicate="intersects")
    cells = at.sum_points(cells, points, "cell_id", COUNT_COL, "buildings", predicate="intersects")
    cells = at.count_points(cells, far, "cell_id", f"settl_{BEYOND}", predicate="intersects")
    cells = at.sum_points(cells, far, "cell_id", COUNT_COL, f"bldg_{BEYOND}", predicate="intersects")
    cells[f"pct_settl_{BEYOND}"] = at.percentage(cells[f"settl_{BEYOND}"], cells["settlements"])
    cells = at.percent_beyond(cells, roads, REACH_M, f"pct_area_{BEYOND}")
    cells = at.zonal_mean(cells, DEM, "mean_elev_m", decimals=1)
    cells = at.zonal_mean(cells, NDVI, "mean_ndvi", decimals=3)

    log.info("Settlements more than %d m from a paved road: %d of %d (%.1f%%)",
             REACH_M, len(far), len(points), 100 * len(far) / len(points))
    log.info("Buildings in those settlements: %d of %d (%.1f%%)",
             far[COUNT_COL].sum(), points[COUNT_COL].sum(),
             100 * far[COUNT_COL].sum() / points[COUNT_COL].sum())
    log.info("Analysis complete: %d cells", len(cells))
    return cells, points


def check(cells, points, area):
    """Test results against things that must be true, and warn if not."""
    counted = cells["settlements"].sum()
    if counted != len(points):
        log.warning("%d settlements fall outside every cell", len(points) - counted)
    else:
        log.info("Check passed: all %d settlements counted once", counted)

    pct = cells[[f"pct_settl_{BEYOND}", f"pct_area_{BEYOND}"]]
    if ((pct < 0) | (pct > 100)).any().any():
        log.warning("Some percentages are outside 0 to 100")
    else:
        log.info("Check passed: every percentage is between 0 and 100")

    ndvi = cells["mean_ndvi"]
    if ((ndvi < -1) | (ndvi > 1)).any():
        log.warning("Some mean NDVI values are outside -1 to 1: check the scale factor and valid range")
    else:
        log.info("Check passed: every mean NDVI is between -1 and 1")

    lga_km2 = area.area.sum() / 1_000_000
    cells_km2 = cells.area.sum() / 1_000_000
    if abs(cells_km2 - lga_km2) > 0.005 * lga_km2:
        log.warning("Cells cover %.1f km2 but the LGA is %.1f km2", cells_km2, lga_km2)
    else:
        log.info("Check passed: cells cover %.1f km2 of the LGA's %.1f km2", cells_km2, lga_km2)


def export(cells, points, roads, area):
    """Write the dataset, a table and a map into the outputs folder."""
    gpkg = OUT_DIR / "cell_indicators.gpkg"
    cells.to_file(gpkg, layer="cell_indicators")
    points.to_file(gpkg, layer="settlement_points")
    table = cells.drop(columns="geometry")
    table.to_csv(OUT_DIR / "cell_indicators.csv", index=False)

    fig, ax = plt.subplots(figsize=(8, 8))
    cells.plot(ax=ax, column=f"bldg_{BEYOND}", cmap="YlOrRd", legend=True,
               edgecolor="white", linewidth=0.3,
               legend_kwds={"label": f"Buildings more than {REACH_M} m from a paved road",
                            "shrink": 0.6})
    roads.plot(ax=ax, color="#1F3B4D", linewidth=0.6, label="Paved road")
    area.boundary.plot(ax=ax, color="#555555", linewidth=0.8)
    ax.legend(loc="lower left")
    ax.set_title(f"Paved-road access gaps per {CELL_M / 1000:g} km cell, Alimosho LGA")
    ax.annotate(
        "Data: GRID3 Nigeria (boundary, roads, settlements, building counts). EPSG:32631.\n"
        "Straight-line distance from a point inside each settlement to the nearest paved road; "
        "roads with no surface value are not counted as paved.",
        xy=(0, -0.05), xycoords="axes fraction", fontsize=6,
    )
    ax.set_axis_off()
    fig.savefig(OUT_DIR / "road_access_map.png", dpi=150, bbox_inches="tight")
    log.info("Wrote outputs to %s", OUT_DIR)


def main():
    """Run the five stages in order: this is the table of contents."""
    start = time.perf_counter()
    area, roads, points, table = load()
    area, roads, points = prepare(area, roads, points)
    cells, points = analyse(area, roads, points, table)
    check(cells, points, area)
    export(cells, points, roads, area)
    log.info("Pipeline finished in %.1f seconds", time.perf_counter() - start)


if __name__ == "__main__":
    main()
