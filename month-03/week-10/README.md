# Week 10: GeoPandas, layers as tables

All scripts run from the repository's top folder, for example `uv run month-03/week-10/explore_pandas.py`.

## Guided practical (Ibadan North starter data)

| Script | What it does | Result |
|---|---|---|
| [explore_pandas.py](explore_pandas.py) | Reads the ward population table and checks head, shape, columns, types and a summary | 12 wards, 2 columns; `AGODI` in capitals and `Sabo ` with a trailing space spotted |
| [filter_sort.py](filter_sort.py) | Filters wards over 35,000, ranks them and adds a population-in-thousands column | 5 wards over 35,000; Agbowo largest (52,300); total 385,800 |
| [explore_layer.py](explore_layer.py) | Opens `wards.gpkg` as a GeoDataFrame | 12 polygons, 4 columns, EPSG:4326, bounds 3.88–3.94 E, 7.38–7.46 N |
| [geom_props.py](geom_props.py) | Checks validity and works out ward areas after reprojecting to EPSG:32631 | 12 of 12 valid, none empty; 58.57 km² in total |
| [csv_to_points.py](csv_to_points.py) | Turns the health facility CSV into a point layer | 41 facilities saved to `data/processed/facilities.gpkg` |
| [join_population.py](join_population.py) | Joins population to wards and counts the matches | 9 of 12 on the first try; 12 of 12 after cleaning names (spaces, capitals, hyphens) |
| [make_map.py](make_map.py) | Maps wards and facilities | [facilities_map.png](facilities_map.png) |
| [save_outputs.py](save_outputs.py) | Saves a copy of the wards layer and a table without geometry | `data/processed/week10_outputs.gpkg`, [wards_table.csv](wards_table.csv) |

## Challenge (my Alimosho data)

My layer is the **GRID3 settlement extents for Alimosho LGA**, the same data as my Month 1 analysis.

The national GRID3 files are about 2 GB each, too big for GitHub, so [prepare_alimosho.py](prepare_alimosho.py) cuts out Alimosho and saves small copies that the challenge scripts read:
`data/processed/alimosho.gpkg` (layers `study_area`, `paved_roads`, `settlements`) and `data/raw/alimosho_settlement_points.csv` (one point inside each settlement). It reproduces my Month 1 counts: 23,019 roads touching Alimosho and 8,313 settlement extents.

| Script | What it does | Result |
|---|---|---|
| [my_explore.py](my_explore.py) | The layer checklist on my settlements | 8,313 multipolygons, 28 columns, EPSG:4326, all valid, none empty. Settled area 166.02 km² of Alimosho's 182.69 km² |
| [my_points.py](my_points.py) | Turns the settlement points CSV into a point layer and checks they fall inside Alimosho | 8,313 points, all inside the boundary; saved to `data/processed/alimosho_points.gpkg` |
| [my_join.py](my_join.py) | Joins my Month 1 paved roads table (`docs/paved_roads.csv`, exported from QGIS) onto the paved roads I cut out in Python, by road `id` | 1,712 of 1,712 Python roads matched on the first try; speed estimate agrees for all 1,712. 31 roads in the Month 1 CSV are not in the Python layer |
| [my_map.py](my_map.py) | Repeats the Month 1 method in code (500 m buffer around paved roads, then the settled area outside it) and maps it | [my_map.png](my_map.png): 71.99 km² of 166.02 km² settled area (43.4%) is more than 500 m from a paved road; 3,549 settlements have some area beyond 500 m |

![Settled areas more than 500 m from a paved road, Alimosho LGA](my_map.png)

**What the join showed:** the 31 extra roads in my Month 1 CSV do not appear anywhere in my current national roads file, so my Month 1 export probably came from an earlier version of the GRID3 roads download. That is why Python finds 1,712 paved roads, not the 1,743 I reported in Month 1, and why 3,549 settlements (not 3,467) have area beyond 500 m. I need to confirm the dataset version before I update the Month 1 figures.

**Caveats (as in Month 1):** roads with an empty surface value are not counted as paved, so the gaps may be overstated; distances are straight-line, not travel distance.

## What went wrong and how I fixed it
- My folder was `month_03/week_10` while the scripts saved to `month-03/week-10`, so `savefig` failed with `FileNotFoundError`. I renamed the folder to match the task.
- My first `clean_name` replaced commas instead of hyphens, so `Oke-Aremo` did not match `Oke Aremo`. Replacing hyphens with spaces gave 12 of 12.
- Setup: Windows Smart App Control blocked the pandas DLLs, and uv first picked Python 3.15, which Rasterio did not support yet. I turned Smart App Control off and pinned Python 3.12.
