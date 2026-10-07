import shutil
import tempfile
import zipfile
from pathlib import Path

import geopandas as gpd


def validate_upload_extension(filename: str) -> str:
    extension = Path(filename).suffix.lower()

    if extension == ".kml":
        return "KML"

    if extension == ".zip":
        return "Shapefile"

    raise ValueError(
        "Unsupported file type. Only .kml and .zip files are accepted."
    )


def safe_extract_zip(zip_path: Path, destination: Path):
    destination = destination.resolve()

    with zipfile.ZipFile(zip_path, "r") as archive:
        for member in archive.infolist():
            member_path = (destination / member.filename).resolve()

            if not str(member_path).startswith(
                str(destination)
            ):
                raise ValueError(
                    "Unsafe ZIP archive: path traversal detected."
                )

        archive.extractall(destination)


def find_shapefile(directory: Path) -> Path:
    shapefiles = list(directory.rglob("*.shp"))

    if not shapefiles:
        raise ValueError(
            "ZIP file does not contain a Shapefile (.shp)."
        )

    if len(shapefiles) > 1:
        raise ValueError(
            "ZIP file contains multiple Shapefiles. "
            "Please provide a ZIP containing one Shapefile."
        )

    return shapefiles[0]


def read_geospatial_file(file_path: Path, file_type: str):
    temporary_directory = None

    try:
        if file_type == "KML":
            gdf = gpd.read_file(
                file_path,
                driver="KML",
            )

            return gdf

        if file_type == "Shapefile":
            temporary_directory = Path(
                tempfile.mkdtemp(
                    prefix="geospatial_extract_"
                )
            )

            safe_extract_zip(
                file_path,
                temporary_directory,
            )

            shapefile_path = find_shapefile(
                temporary_directory
            )

            gdf = gpd.read_file(shapefile_path)

            return gdf

        raise ValueError(
            f"Unsupported file type: {file_type}"
        )

    finally:
        if temporary_directory is not None:
            shutil.rmtree(
                temporary_directory,
                ignore_errors=True,
            )