# Geospatial File Measurement API

A FastAPI backend that accepts geospatial files, extracts their features, handles coordinate reference systems, and calculates measurements for supported geometries.

## Problem Statement

The service accepts:

- `.kml` files
- `.zip` files containing a Shapefile

For every feature, the application extracts:

- Feature ID/index
- Geometry type
- Geometry
- CRS
- Properties/attributes

The application calculates:

- Polygon area
- LineString length
- No measurement for Point
- Graceful responses for unsupported geometry types

---

# Technology Stack

- Python
- FastAPI
- Uvicorn
- GeoPandas
- Shapely
- PyProj
- Fiona / Pyogrio
- SQLAlchemy
- SQLite
- Pytest

---

# Project Structure

```text
app/
├── main.py
├── config.py
├── database.py
├── models.py
├── schemas.py
├── api/
│   └── files.py
└── services/
    ├── file_service.py
    └── geospatial.py

tests/
└── test_api.py

samples/
├── sample.kml
└── sample_shapefile.zip

data/
└── uploads/