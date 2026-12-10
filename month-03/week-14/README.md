# Week 14: the Month 3 pipeline

One command, from the repository's top folder, turns my Alimosho inputs into an analysis-ready dataset, a table, a map and a log:

```
uv run month-03/week-14/pipeline.py
```

The full write-up (question, inputs, outputs, findings and limitations) is in the [month README](../README.md).

## Files

| File | What it is |
|---|---|
| [pipeline.py](pipeline.py) | The recipe: a settings block, the five stages `load`, `prepare`, `analyse`, `check` and `export`, and `if __name__ == "__main__":` |
| [access_tools.py](access_tools.py) | The toolbox: 13 functions, each with a one-line docstring. Nothing runs when it is imported |
| [outputs/](outputs/) | What one run writes: `cell_indicators.gpkg`, `cell_indicators.csv`, `road_access_map.png` and `pipeline.log` |

## Reference build first

I built the teaching pipeline (`ward_tools.py` on the Ibadan North data) exactly as in the pack and committed it first, as commit `04ec8d2` "Week 14: reference pipeline on the teaching data". Its output matched the pack's table for all 12 wards. For example, Agbowo had 0 facilities, 3.87 km to the nearest, 100.0% beyond 2 km, 218.4 m, NDVI 0.279 and 52,300 people. Deleting the outputs and running it again gave the same files.

I then turned the same two files into my own pipeline. I renamed `ward_tools.py` to `access_tools.py` because my polygons are 1 km grid cells, not wards.

## What I changed from the reference

- **Settings.** They point at my GRID3 layers, the settlement CSV, the SRTM tile and my Week 12 NDVI, with `CELL_M = 1000` and `REACH_M = 500`. The column names and the map legend are built from `REACH_M`, so changing the distance needs no other edit.
- **Polygons.** My data has no ward boundaries for Alimosho, so `make_grid` builds 1 km cells cut to the LGA boundary. They are the same 223 cells as in Week 11.
- **Table join.** Building counts come from the GRID3 settlement attribute table. They are joined to the settlement points by `settlement_id` through `clean_name`, with `validate="many_to_one"`, so a duplicated ID in the table stops the run instead of quietly doubling settlements.
- **New functions** that are not in the teaching toolbox:
  - `load_table`
  - `make_grid`
  - `nearest_distance_m`
  - `points_in_polygons`
  - `sum_points`
  - `percentage`

  `count_points` now takes a `predicate` and keeps one cell per point. With `"intersects"`, a settlement exactly on a cell edge is counted once rather than missed.
- **Checks.** There are four, all written to the log:
  - every settlement is counted in exactly one cell;
  - every percentage is between 0 and 100;
  - every mean NDVI is between −1 and 1 (my first Week 12 NDVI, which reached 3.57, would fail this);
  - the cells add up to the LGA's area.

  A fifth warning in `analyse()` fires if any settlement gets no building count.

## Proof it runs, and is reproducible

The latest [pipeline.log](outputs/pipeline.log) (timestamps removed):

```
INFO Loaded 1 boundary, 1712 paved roads, 8313 settlement points, 8313 building-count rows
INFO Reprojected everything to EPSG:32631
INFO Settlements more than 500 m from a paved road: 2985 of 8313 (35.9%)
INFO Buildings in those settlements: 197474 of 519594 (38.0%)
INFO Analysis complete: 223 cells
INFO Check passed: all 8313 settlements counted once
INFO Check passed: every percentage is between 0 and 100
INFO Check passed: every mean NDVI is between -1 and 1
INFO Check passed: cells cover 182.7 km2 of the LGA's 182.7 km2
INFO Wrote outputs to month-03\week-14\outputs
INFO Pipeline finished in 4.4 seconds
```

I deleted `outputs/` and ran the command again. The CSV and the map came back byte-for-byte identical. The GeoPackage records when it was written, so its bytes change on every run even though its contents do not.

The pipeline also agrees with my earlier scripts. For all 223 cells, these numbers match Weeks 11 and 12 exactly:
- settlements per cell;
- settlements more than 500 m from a paved road;
- the cell centres;
- mean NDVI;
- mean elevation.

The pipeline does no new analysis there; it does the old analysis reliably, in one go.
