# Month 3: Geospatial Python and automation

## The question

Which parts of Alimosho LGA, Lagos State, have the most settlements and buildings more than 500 m from a paved road?

## What the pipeline does

[pipeline.py](week-14/pipeline.py) runs five stages, using the functions in [access_tools.py](week-14/access_tools.py):

1. **load** reads the Alimosho boundary, the paved roads, the settlement points CSV and the building-count table. It stops with a clear message if a layer is empty, has no CRS or is missing a column.
2. **prepare** puts every layer in EPSG:32631 (UTM zone 31N, in metres) and repairs any invalid geometry.
3. **analyse** has four steps:
   - joins building counts to the settlements;
   - measures each settlement's straight-line distance to the nearest paved road;
   - builds 1 km cells cut to the LGA boundary;
   - adds the indicators below to each cell.
4. **check** tests the results against things that must be true and logs a warning if one fails:
   - every settlement is counted once;
   - every percentage is between 0 and 100;
   - every mean NDVI is between −1 and 1;
   - the cells add up to the LGA's area.

   `analyse` also warns if any settlement gets no building count.
5. **export** writes a GeoPackage, a CSV, a map and a log.

Indicators for each 1 km cell:

| Column | What it means | How |
|---|---|---|
| `area_km2` | Area of the cell inside the LGA | Geometry, in EPSG:32631 |
| `settlements` | GRID3 settlements in the cell | Spatial join (points in polygons) |
| `buildings` | Buildings in those settlements | Sum of `building_count` from the joined table |
| `settl_beyond_500m` | Settlements more than 500 m from a paved road | Nearest-distance join, then count |
| `bldg_beyond_500m` | Buildings in those settlements | Nearest-distance join, then sum |
| `pct_settl_beyond_500m` | Share of the cell's settlements beyond 500 m (blank if it has none) | From the two counts |
| `pct_area_beyond_500m` | Share of the cell's area more than 500 m from any paved road | 500 m buffer, dissolve, difference |
| `mean_elev_m` | Mean elevation | Zonal mean of the SRTM raster |
| `mean_ndvi` | Mean NDVI, 28 January 2026 | Zonal mean of the Landsat 9 NDVI raster |
| `lon`, `lat` | Centre of the cell, for finding it on a map | Centroid, in EPSG:4326 |

## How to run it

1. Clone the repository and run `uv sync` to install the environment.
2. Put the input files in place (see [data-notes.md](../data-notes.md) for the sources):
   - `data/processed/alimosho.gpkg` and `data/raw/alimosho_settlement_points.csv` are already in the repository.
   - The two rasters are not, because `.gitignore` excludes `.tif` files. Download the SRTM tile and the Landsat 9 bands from USGS EarthExplorer into `data/raw/`. Then run `uv run month-03/week-12/my_index.py` once to make `data/processed/alimosho_ndvi.tif`.
3. From the repository root, run `uv run month-03/week-14/pipeline.py`

It takes about 5 seconds. To test that it is reproducible, delete `month-03/week-14/outputs` and run it again: the CSV and the map come back identical.

## Inputs

| File | Source | Notes |
|---|---|---|
| `data/processed/alimosho.gpkg`, layer `study_area` | GRID3 Nigeria, Operational LGA Boundaries (Sep 2025) | Alimosho LGA only, cut from the national file by [prepare_alimosho.py](week-10/prepare_alimosho.py) |
| `data/processed/alimosho.gpkg`, layer `paved_roads` | GRID3 Nigeria, Roads v1.0 (March 2025) | 1,712 roads touching Alimosho with `road_surface` = `paved` |
| `data/processed/alimosho.gpkg`, layer `settlements` (read as a table) | GRID3 Nigeria, Settlement Extents v4.1 | `settlement_id` and `building_count`, joined to the points by `settlement_id` |
| `data/raw/alimosho_settlement_points.csv` | Made from the settlement extents by [prepare_alimosho.py](week-10/prepare_alimosho.py) | One point inside each of the 8,313 settlements, with `longitude` and `latitude` |
| `data/raw/n06_e003_1arc_v3.tif` | USGS EarthExplorer, SRTM 1 Arc-Second Global v3 | About 30 m, EPSG:4326. Not on GitHub |
| `data/processed/alimosho_ndvi.tif` | USGS EarthExplorer, Landsat 9 Collection 2 Level-2, 28 January 2026 | NDVI cut to Alimosho by [my_index.py](week-12/my_index.py). Not on GitHub |

## Outputs

All outputs are written to [week-14/outputs/](week-14/outputs/).

| File | What it holds |
|---|---|
| `cell_indicators.gpkg` | Layer `cell_indicators`: the 223 cells with every indicator. Layer `settlement_points`: the 8,313 settlements with `building_count` and `road_m` (distance to the nearest paved road) |
| `cell_indicators.csv` | The same cell table without geometry, for spreadsheets |
| `road_access_map.png` | Map of buildings more than 500 m from a paved road per 1 km cell, with the paved roads and a legend |
| `pipeline.log` | What happened on the latest run: input counts, the CRS, the results of the checks and the run time |

![Buildings more than 500 m from a paved road per 1 km cell, Alimosho LGA](week-14/outputs/road_access_map.png)

## Findings

2,985 of Alimosho's 8,313 settlements (35.9%) are more than 500 m in a straight line from a paved road, and they hold 197,474 of its 519,594 buildings (38.0%).

The gaps are concentrated, not spread evenly: 74 of the 223 cells each have 1,000 or more such buildings. The worst cells, where every settlement is beyond 500 m, form four clusters:
- the west, around 6.56° N, 3.22° E, where cell 85 has the most (4,096 buildings);
- the north-east, around 6.62° N, 3.28° E (cells 242 and 267: 4,089 and 3,834 buildings);
- the centre, around 6.59° N, 3.26° E;
- the south, around 6.52° to 6.54° N, 3.24° to 3.25° E.

The 91 cells where half or more of the settlements are beyond 500 m hold 154,535 (78%) of those far buildings. On average they are greener (mean NDVI 0.33 against 0.23) and lower-lying (16 m against 30 m) than the other cells with settlements.

## Limitations

- **"Paved" means recorded as paved.** Only about 7.6% of GRID3 road features in Alimosho (1,743 of 23,019) are recorded as paved, and many have no surface value at all. Roads with no value are treated as not paved, so the gaps are probably overstated, and some may be data gaps rather than real ones.
- **Straight-line distance, not travel distance.** A settlement 300 m from a paved road may be much further by the actual street network, or cut off by a canal, rail line or wall. The reverse cannot happen: travel distance is never shorter.
- **One point per settlement.** Each settlement is measured from one point inside it. A large settlement can have edges that are closer to a road, or further from it, than its point.
- **Buildings are not people.** `building_count` comes from GRID3's settlement extents, which counts footprints, not households or residents. It does not distinguish houses from shops or storeys. It also comes from a different source from the HOT OSM buildings I counted in Month 1 (331,047), so the two totals differ.
- **Cells are an arbitrary unit.** Moving the grid would change the per-cell numbers. Edge cells can be slivers of almost no area, so their percentages rest on very few settlements. Three sliver cells (under 0.001 km², with no settlements) have no elevation value and two have no NDVI, because no raster cell centre falls inside them.
- **Rasters from one moment.** NDVI is from one dry-season date (28 January 2026), with 1.3% of cells left out for invalid reflectance. SRTM elevation dates from 2000 and measures the surface, including buildings and trees. That far-from-road cells are greener and lower is a pattern, not a cause.

## Weekly work

- [Week 10](week-10/) GeoPandas
- [Week 11](week-11/) CRS and spatial operations
- [Week 12](week-12/) Rasters
- [Week 13](week-13/) Batch processing
- [Week 14](week-14/) Pipeline
