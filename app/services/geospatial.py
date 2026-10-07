import json
from typing import Any

import geopandas as gpd
from shapely.geometry import mapping


SUPPORTED_FILE_TYPES = {
    ".kml": "KML",
    ".zip": "Shapefile",
}


def crs_to_string(crs) -> str | None:
    if crs is None:
        return None

    try:
        authority = crs.to_authority()

        if authority:
            return f"{authority[0]}:{authority[1]}"

        return crs.to_string()

    except Exception:
        return str(crs)


def serialize_value(value: Any):
    if value is None:
        return None

    if hasattr(value, "item"):
        try:
            return value.item()
        except Exception:
            pass

    if isinstance(value, (str, int, float, bool)):
        return value

    return str(value)


def properties_to_dict(row) -> dict:
    result = {}

    for column in row.index:
        if column == "geometry":
            continue

        result[str(column)] = serialize_value(row[column])

    return result


def geometry_to_geojson(geometry) -> dict | None:
    if geometry is None or geometry.is_empty:
        return None

    return mapping(geometry)


def determine_measurement_crs(gdf: gpd.GeoDataFrame):
    if gdf.crs is None:
        return None

    if not gdf.crs.is_geographic:
        return gdf.crs

    try:
        return gdf.estimate_utm_crs()
    except Exception:
        return None


def process_geodataframe(gdf: gpd.GeoDataFrame):
    source_crs = crs_to_string(gdf.crs)

    measurement_crs = determine_measurement_crs(gdf)

    measured_gdf = None

    if measurement_crs is not None:
        try:
            measured_gdf = gdf.to_crs(measurement_crs)
        except Exception:
            measured_gdf = None

    measurement_crs_string = crs_to_string(measurement_crs)

    features = []

    for index, row in gdf.iterrows():
        geometry = row.geometry

        geometry_type = (
            geometry.geom_type
            if geometry is not None
            else "Unknown"
        )

        feature = {
            "feature_id": int(index)
            if isinstance(index, int)
            else len(features),
            "geometry_type": geometry_type,
            "geometry": geometry_to_geojson(geometry),
            "crs": source_crs,
            "properties": properties_to_dict(row),
            "measurement_type": None,
            "measurement_value": None,
            "measurement_unit": None,
            "measurement_status": "NOT_REQUIRED",
            "measurement_error": None,
        }

        if geometry is None or geometry.is_empty:
            feature["measurement_status"] = "NO_GEOMETRY"

        elif geometry_type in {"Polygon", "MultiPolygon"}:
            if measured_gdf is None:
                feature["measurement_status"] = "NO_CRS"
                feature["measurement_error"] = (
                    "A projected CRS could not be determined. "
                    "Area cannot be calculated safely."
                )
            else:
                measured_geometry = measured_gdf.loc[
                    index,
                    "geometry",
                ]

                feature["measurement_type"] = "area"
                feature["measurement_value"] = float(
                    measured_geometry.area
                )
                feature["measurement_unit"] = "square_meters"
                feature["measurement_status"] = "COMPLETED"

        elif geometry_type in {"LineString", "MultiLineString"}:
            if measured_gdf is None:
                feature["measurement_status"] = "NO_CRS"
                feature["measurement_error"] = (
                    "A projected CRS could not be determined. "
                    "Length cannot be calculated safely."
                )
            else:
                measured_geometry = measured_gdf.loc[
                    index,
                    "geometry",
                ]

                feature["measurement_type"] = "length"
                feature["measurement_value"] = float(
                    measured_geometry.length
                )
                feature["measurement_unit"] = "meters"
                feature["measurement_status"] = "COMPLETED"

        elif geometry_type == "Point":
            feature["measurement_status"] = "NOT_REQUIRED"

        else:
            feature["measurement_status"] = "NOT_SUPPORTED"
            feature["measurement_error"] = (
                f"Measurement is not implemented for "
                f"geometry type '{geometry_type}'."
            )

        features.append(feature)

    return {
        "source_crs": source_crs,
        "measurement_crs": measurement_crs_string,
        "features": features,
    }