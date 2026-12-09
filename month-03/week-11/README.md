# Week 11: coordinate reference systems and spatial operations

**CRS used for all measuring: EPSG:32631 (WGS 84 / UTM zone 31N).** My layers are stored in EPSG:4326 (degrees). Alimosho sits at about 3.2° E, inside UTM zone 31N (0° to 6° E), and `estimate_utm_crs()` suggested the same zone. Every area, length, buffer and distance below was measured after `to_crs(epsg=32631)`.

All scripts run from the repository's top folder, for example `uv run month-03/week-11/spatial_ops.py`.

## Guided practical (Ibadan North starter data)

| Script | What it does | Result |
|---|---|---|
| [area_wrong_and_right.py](area_wrong_and_right.py) | Area in EPSG:4326 versus area after reprojecting | 0.0004 "square degrees" per ward (meaningless, with a warning) versus 4.88 km² per ward; 58.6 km² in total |
| [set_vs_to.py](set_vs_to.py) | Agodi's first corner after `to_crs` and after `set_crs` | `to_crs`: (599327.3, 815857.1), same place in metres. `set_crs`: still (3.9, 7.38), now mislabelled as metres, so the ward would land in the sea |
| [one_point.py](one_point.py) | Converts one longitude/latitude point with a pyproj `Transformer` | (3.8964, 7.4443) becomes easting 598,915.6 m, northing 822,965.4 m |
| [spatial_ops.py](spatial_ops.py) | 2 km buffers, then a spatial join to count facilities per ward | 41 facilities buffered; 41 of 41 counted in a ward; Sabo has the most (9) and five wards have none |
| [coverage_gap.py](coverage_gap.py) | Overlay difference: the part of each ward more than 2 km from any facility | Seven wards fully covered; Samonda and Agbowo 100% uncovered, Ashi 85.3% |
| [nearest.py](nearest.py) | Nearest facility to each ward centre | Yemetu 0.12 km to Clinic 1; Agbowo furthest, 3.87 km to Clinic 35 |
| [clip_dissolve.py](clip_dissolve.py) | Clips roads to Agodi and dissolves wards into the LGA | 2 roads, 1.21 km in Agodi; one LGA outline (Ibadan North) of 58.6 km² |
| [fix_geometry.py](fix_geometry.py) | Builds a self-crossing "bow tie" polygon and repairs it | Invalid: self-intersection at (1, 1); after `make_valid` it is valid, as a MultiPolygon |

## Challenge (my Alimosho data)

| Script | What it does | Result |
|---|---|---|
| [my_crs.py](my_crs.py) | Checks the CRS of my three layers, asks GeoPandas for a UTM zone, then measures wrong and right | All three in EPSG:4326 (degrees); suggested EPSG:32631. Alimosho is 0.0149 square degrees (meaningless) or 182.69 km²; settled area 166.02 km²; paved roads 217.8 km |
| [my_validity.py](my_validity.py) | Counts invalid, empty and missing geometries | All 1 + 1,712 + 8,313 features valid; nothing to fix |
| [my_reach.py](my_reach.py) | Nearest join: the distance from a point inside each settlement to the nearest paved road | 8,313 settlements measured; median 333 m, maximum 5.2 km. **2,985 settlements (35.9%) are more than 500 m from a paved road**, and 1,359 are more than 1 km away |
| [my_count.py](my_count.py) | Points per polygon: counts settlements per 1 km grid cell (spatial join), then maps where the gaps cluster | 223 cells; 8,313 of 8,313 settlements counted. The worst cells hold 50 to 64 settlements each, all or nearly all beyond 500 m |

Result layers are saved in `data/processed/alimosho_week11.gpkg`: `settlement_access` (each settlement's distance to the nearest paved road) and `gap_grid` (counts per 1 km cell).

![Settlements per 1 km cell more than 500 m from a paved road, Alimosho LGA](gap_grid_map.png)

**Where the major gaps are:** the darkest cells form a band through the west and centre of Alimosho, around 6.56° to 6.60° N and 3.22° to 3.26° E, with a second cluster in the north-east around 6.63° N, 3.28° E. Each of these cells has 50 or more settlements whose nearest paved road is, on median, about 0.8 to 1.6 km away.

**Why this differs from Week 10's 43.4%:** Week 10 measured settled *area* outside a 500 m buffer. This week measures one *point per settlement*, so a large settlement that is partly near a road counts as one settlement, and its point may sit inside the 500 m.

## Limitation of my method

Distances are straight lines from one point inside each settlement to the nearest road marked `paved`. They are not travel distances along the road network, and roads with an empty surface value are treated as unpaved, so the gaps are probably overstated. Only roads that touch Alimosho are included, so settlements near the LGA edge may have a closer paved road just outside the boundary.
