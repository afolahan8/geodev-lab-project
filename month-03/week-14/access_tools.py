"""Reusable functions for the Month 3 pipeline: road access in any area, any polygons."""
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.mask import mask
from shapely.geometry import box


def load_layer(path, layer=None):
    """Read a vector layer, refusing one that is empty or has no CRS."""
    data = gpd.read_file(path, layer=layer)
    if data.empty:
        raise ValueError(f"{path} has no features")
    if data.crs is None:
        raise ValueError(f"{path} has no CRS; set it before running")
    return data


def load_points_from_csv(path, lon_col="longitude", lat_col="latitude"):
    """Turn a CSV with coordinate columns into a point layer in EPSG:4326."""
    table = pd.read_csv(path)
    missing = {lon_col, lat_col} - set(table.columns)
    if missing:
        raise ValueError(f"{path} is missing columns: {sorted(missing)}")
    return gpd.GeoDataFrame(
        table,
        geometry=gpd.points_from_xy(table[lon_col], table[lat_col]),
        crs="EPSG:4326",
    )


def load_table(path, columns, layer=None):
    """Read a CSV, or a layer's attribute table without geometry, keeping only the named columns."""
    if Path(path).suffix.lower() == ".csv":
        table = pd.read_csv(path)
    else:
        table = pd.DataFrame(gpd.read_file(path, layer=layer, ignore_geometry=True))
    missing = set(columns) - set(table.columns)
    if missing:
        raise ValueError(f"{path} is missing columns: {sorted(missing)}")
    if table.empty:
        raise ValueError(f"{path} has no rows")
    return table[columns].copy()


def prepare(layer, crs):
    """Reproject a layer and repair any invalid geometry."""
    layer = layer.to_crs(crs)
    layer["geometry"] = layer.make_valid()
    return layer


def make_grid(area, size_m, id_col="cell_id"):
    """Cover an area with square cells of size_m metres, cut to its outline, with centre lon/lat."""
    minx, miny, maxx, maxy = area.total_bounds
    cells = []
    x = minx
    while x < maxx:
        y = miny
        while y < maxy:
            cells.append(box(x, y, x + size_m, y + size_m))
            y += size_m
        x += size_m
    grid = gpd.GeoDataFrame({id_col: range(1, len(cells) + 1)}, geometry=cells, crs=area.crs)
    grid = gpd.clip(grid, area)
    grid = grid[grid.geom_type.isin(["Polygon", "MultiPolygon"])]
    grid = grid.sort_values(id_col).reset_index(drop=True)
    centres = grid.centroid.to_crs("EPSG:4326")
    grid["lon"] = centres.x.round(4)
    grid["lat"] = centres.y.round(4)
    return grid


def nearest_distance_m(features, targets, out_col):
    """Add the distance in metres from each feature to the nearest target feature."""
    nearest = gpd.sjoin_nearest(
        features[["geometry"]], targets[["geometry"]], how="left", distance_col="d"
    )
    nearest = nearest[~nearest.index.duplicated(keep="first")]
    features[out_col] = nearest["d"].round(1)
    return features


def points_in_polygons(polygons, points, id_col, predicate="within"):
    """Tag each point with the polygon it falls in, keeping one polygon per point."""
    joined = gpd.sjoin(
        points, polygons[[id_col, "geometry"]], how="inner", predicate=predicate
    )
    return joined[~joined.index.duplicated(keep="first")]


def count_points(polygons, points, id_col, out_col, predicate="within"):
    """Add a column counting the points inside each polygon, zeros included."""
    joined = points_in_polygons(polygons, points, id_col, predicate)
    counts = joined.groupby(id_col).size().rename(out_col).reset_index()
    result = polygons.merge(counts, on=id_col, how="left")
    result[out_col] = result[out_col].fillna(0).astype(int)
    return result


def sum_points(polygons, points, id_col, value_col, out_col, predicate="within"):
    """Add a column summing a whole-number point attribute inside each polygon, zeros included."""
    joined = points_in_polygons(polygons, points, id_col, predicate)
    sums = joined.groupby(id_col)[value_col].sum().rename(out_col).reset_index()
    result = polygons.merge(sums, on=id_col, how="left")
    result[out_col] = result[out_col].fillna(0).astype(int)
    return result


def percentage(part, whole, decimals=1):
    """Return part as a percentage of whole, left blank (NaN) where whole is zero."""
    return (100 * part / whole.where(whole > 0)).round(decimals)


def percent_beyond(polygons, targets, distance_m, out_col):
    """Add the percentage of each polygon farther than distance_m from any target feature."""
    reach = targets[["geometry"]].copy()
    reach["geometry"] = reach.buffer(distance_m)
    reach = reach.dissolve()
    outside = polygons.geometry.difference(reach.geometry.iloc[0])
    polygons[out_col] = (outside.area / polygons.area * 100).round(1)
    return polygons


def zonal_mean(polygons, raster_path, out_col, decimals=2):
    """Add the mean raster value inside each polygon, ignoring nodata."""
    with rasterio.open(raster_path) as src:
        shapes = polygons.to_crs(src.crs).geometry
        means = []
        for geom in shapes:
            cells, _ = mask(src, [geom], crop=True, filled=False)
            means.append(float(cells.mean()) if cells.count() > 0 else np.nan)
    polygons[out_col] = np.round(means, decimals)
    return polygons


def clean_name(name):
    """Make a place name or ID comparable: no outer spaces, capitals, no hyphens."""
    return str(name).strip().upper().replace("-", " ")
