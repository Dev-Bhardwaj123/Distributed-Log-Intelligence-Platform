from pathlib import Path

import geopandas as gpd
from shapely.geometry import Polygon, LineString, Point


output_directory = Path("samples/generated_shapefile")

output_directory.mkdir(
    parents=True,
    exist_ok=True,
)


geometries = [
    Polygon(
        [
            (80.9400, 26.8400),
            (80.9410, 26.8400),
            (80.9410, 26.8410),
            (80.9400, 26.8410),
            (80.9400, 26.8400),
        ]
    ),
    LineString(
        [
            (80.9400, 26.8400),
            (80.9410, 26.8410),
        ]
    ),
    Point(
        80.9405,
        26.8405,
    ),
]


names = [
    "Sample Polygon",
    "Sample Line",
    "Sample Point",
]


gdf = gpd.GeoDataFrame(
    {
        "name": names,
    },
    geometry=geometries,
    crs="EPSG:4326",
)


output_path = (
    output_directory / "sample.shp"
)

gdf.to_file(
    output_path,
    driver="ESRI Shapefile",
)


print(
    f"Shapefile created at: {output_path}"
)