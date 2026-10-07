# Geospatial File Measurement API

A FastAPI backend service that accepts geospatial files, processes their features, and returns measurement information.

The application supports:

- `.kml` files
- `.zip` files containing a Shapefile

It extracts feature information including feature index, geometry type, geometry, CRS, and properties. It calculates area for polygons and length for LineStrings, while handling Points and unsupported geometries gracefully.

---

# 1) Setup

## Prerequisites

Make sure the following are installed:

- Python 3.10 or higher
- Git

## Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd Geospatial-file-API
```

## Create a Virtual Environment

### Windows PowerShell

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell prevents activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate again:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Linux/macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
```

## Install Dependencies

With the virtual environment activated:

```bash
pip install -r requirements.txt
```

## Environment Configuration

Create a `.env` file from `.env.example`.

### Windows

```powershell
Copy-Item .env.example .env
```

### Linux/macOS

```bash
cp .env.example .env
```

The default configuration is:

```env
APP_NAME=Geospatial File Measurement API
DATABASE_URL=sqlite:///./geospatial.db
UPLOAD_DIR=./data/uploads
MAX_UPLOAD_SIZE_MB=25
```

## Run the Application

Start the FastAPI server:

```bash
python -m uvicorn app.main:app --reload
```

The application will be available at:

```text
http://127.0.0.1:8000
```

Interactive API documentation is available at:

```text
http://127.0.0.1:8000/docs
```

The database is automatically initialized when the application starts.

## Run Tests

The FastAPI server does not need to be running for automated tests.

Run:

```bash
pytest -q
```

---

# 2) API

The application provides the following endpoints.

## Health Check

### Request

```http
GET /health
```

### Example

```bash
curl http://127.0.0.1:8000/health
```

### Response

```json
{
  "status": "ok"
}
```

---

## Upload Geospatial File

### Endpoint

```http
POST /api/files/
```

### Description

Uploads and processes a geospatial file.

Supported formats:

```text
.kml
.zip containing a Shapefile
```

The uploaded file is processed immediately and the API returns information about the processed file.

### Example — KML

```bash
curl -X POST \
  "http://127.0.0.1:8000/api/files/" \
  -H "accept: application/json" \
  -F "file=@samples/sample.kml"
```

### Example — Shapefile ZIP

```bash
curl -X POST \
  "http://127.0.0.1:8000/api/files/" \
  -H "accept: application/json" \
  -F "file=@samples/sample_shapefile.zip"
```

### Example Response

```json
{
  "id": "abc123",
  "filename": "survey.kml",
  "feature_count": 3,
  "crs": "EPSG:4326",
  "measurement_crs": "EPSG:32644",
  "status": "COMPLETED",
  "error_message": null,
  "created_at": "2026-01-01T12:00:00"
}
```

The actual ID, timestamp, and measurement CRS depend on the uploaded file.

---

## Get File Information

### Endpoint

```http
GET /api/files/{id}/
```

### Description

Returns information about a previously uploaded file.

### Example Request

```bash
curl \
  "http://127.0.0.1:8000/api/files/abc123/"
```

### Example Response

```json
{
  "id": "abc123",
  "filename": "survey.kml",
  "feature_count": 3,
  "crs": "EPSG:4326",
  "measurement_crs": "EPSG:32644",
  "status": "COMPLETED",
  "error_message": null,
  "created_at": "2026-01-01T12:00:00"
}
```

---

## Get Measurements

### Endpoint

```http
GET /api/files/{id}/measurements/
```

### Description

Returns feature-level information and measurements for the uploaded file.

### Example Request

```bash
curl \
  "http://127.0.0.1:8000/api/files/abc123/measurements/"
```

### Example Response

```json
{
  "file_id": "abc123",
  "filename": "survey.kml",
  "count": 3,
  "measurement_crs": "EPSG:32644",
  "features": [
    {
      "feature_id": 0,
      "geometry_type": "Polygon",
      "geometry": {},
      "crs": "EPSG:4326",
      "properties": {
        "Name": "Sample Polygon"
      },
      "measurement_type": "area",
      "measurement_value": 10000.12,
      "measurement_unit": "square_meters",
      "measurement_status": "COMPLETED",
      "measurement_error": null
    },
    {
      "feature_id": 1,
      "geometry_type": "LineString",
      "geometry": {},
      "crs": "EPSG:4326",
      "properties": {
        "Name": "Sample Line"
      },
      "measurement_type": "length",
      "measurement_value": 142.23,
      "measurement_unit": "meters",
      "measurement_status": "COMPLETED",
      "measurement_error": null
    },
    {
      "feature_id": 2,
      "geometry_type": "Point",
      "geometry": {},
      "crs": "EPSG:4326",
      "properties": {
        "Name": "Sample Point"
      },
      "measurement_type": null,
      "measurement_value": null,
      "measurement_unit": null,
      "measurement_status": "NOT_REQUIRED",
      "measurement_error": null
    }
  ]
}
```

---

# 3) Architecture

## Application Structure

The application is divided into separate layers so that API handling, file processing, geospatial processing, database operations, and response schemas remain separated.

```text
Geospatial-file-API/
│
├── app/
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   │
│   ├── api/
│   │   └── files.py
│   │
│   └── services/
│       ├── file_service.py
│       └── geospatial.py
│
├── tests/
│   └── test_api.py
│
├── samples/
├── data/
├── requirements.txt
├── Dockerfile
└── README.md
```

### `app/main.py`

Creates the FastAPI application, initializes the database, registers the API routes, and provides the health endpoint.

### `app/api/files.py`

Contains the REST API endpoints for:

- File upload
- File information
- Measurements

### `app/services/file_service.py`

Handles file-specific operations:

- File extension validation
- KML reading
- ZIP extraction
- Shapefile discovery
- Temporary directory cleanup

### `app/services/geospatial.py`

Contains the main geospatial processing logic:

- CRS detection
- CRS transformation
- Feature extraction
- Geometry conversion
- Polygon area calculation
- LineString length calculation
- Unsupported geometry handling

### `app/models.py`

Defines the SQLAlchemy database models for uploaded files and processed features.

### `app/schemas.py`

Defines the Pydantic schemas used for API responses.

### `app/database.py`

Configures SQLite and SQLAlchemy and provides database sessions.

### `app/config.py`

Contains application configuration loaded from environment variables.

---

## File-Processing Flow

The file-processing flow is:

```text
Client
   |
   | POST /api/files/
   v
File Upload
   |
   v
Validate File Type
   |
   v
Validate File Size
   |
   +-------------------+
   |                   |
   v                   v
  KML                 ZIP
   |                   |
   |              Extract ZIP
   |                   |
   |              Find .shp
   |                   |
   +---------+---------+
             |
             v
         GeoPandas
             |
             v
       GeoDataFrame
             |
             v
     Extract Features
             |
             v
       Detect CRS
             |
             v
   Calculate Measurements
             |
             v
      Store Results
             |
             v
       API Response
```

For a KML file, GeoPandas reads the file directly.

For a ZIP file, the application extracts the archive into a temporary directory, locates the Shapefile, reads it using GeoPandas, and removes the temporary directory after processing.

---

## Measurement Calculation Flow

Each feature is examined individually based on its geometry type.

### Polygon

For Polygon and MultiPolygon geometries:

```text
Polygon
   |
   v
Check CRS
   |
   v
Transform to projected CRS
   |
   v
Calculate area
   |
   v
Return square meters
```

The calculation uses the projected geometry's area.

### LineString

For LineString and MultiLineString geometries:

```text
LineString
    |
    v
Check CRS
    |
    v
Transform to projected CRS
    |
    v
Calculate length
    |
    v
Return meters
```

### Point

Points require no measurement.

The response contains:

```text
measurement_status = NOT_REQUIRED
```

### Unsupported Geometry

Unsupported geometries are handled without crashing the complete file-processing operation.

The feature receives:

```text
measurement_status = NOT_SUPPORTED
```

along with an explanatory error message.

---

## CRS Handling

Coordinate Reference Systems are important when calculating geospatial measurements.

A geographic CRS such as:

```text
EPSG:4326
```

uses latitude and longitude coordinates expressed in degrees.

Area and distance should therefore not be calculated directly from these coordinates.

The application follows this flow:

```text
Source CRS
    |
    v
Is CRS geographic?
    |
    +---- No ----> Use existing projected CRS
    |
    +---- Yes
             |
             v
       Estimate UTM CRS
             |
             v
       Transform geometry
             |
             v
        Calculate area
        or length
```

For geographic data, the application estimates an appropriate UTM projected CRS using GeoPandas.

The geometry is then transformed using the selected projected CRS before measurements are calculated.

This means:

- Polygon area is returned in square meters.
- LineString length is returned in meters.

If the source file does not contain CRS information, the application does not assume EPSG:4326. Instead, the measurement is marked as unavailable because calculating a metric measurement without knowing the source CRS could produce incorrect results.

---

# 4) Design Decisions

## FastAPI

FastAPI was selected because the assignment requires a backend API and FastAPI provides a lightweight approach for building REST services.

It also provides automatic OpenAPI documentation and an interactive Swagger UI, which makes the API easy to test and demonstrate.

Django with Django REST Framework was another valid option from the assignment, but FastAPI was selected because this project does not require Django's larger web application ecosystem.

---

## GeoPandas for Geospatial Processing

GeoPandas was selected because it provides convenient support for reading vector geospatial data and working with:

- Geometries
- Attributes
- CRS
- Coordinate transformations

Implementing KML and Shapefile parsing manually would add unnecessary complexity and increase the likelihood of geospatial processing errors.

---

## Shapely for Geometry Measurements

Shapely geometry objects provide the required geometric operations.

Polygon measurements use:

```python
geometry.area
```

Line measurements use:

```python
geometry.length
```

These operations are performed after transforming the geometry into an appropriate projected CRS.

---

## UTM for Geographic Measurements

When the source data uses geographic coordinates, such as EPSG:4326, the application estimates an appropriate UTM CRS before calculating measurements.

This was selected as a practical strategy because it provides a locally appropriate projected coordinate system while keeping the implementation relatively simple.

Another possible approach would be to use a globally fixed projected CRS, but that would be less appropriate for datasets located in different geographic regions.

---

## SQLite

SQLite was selected for persistence because the assignment does not require a production database server.

Advantages include:

- No separate database installation.
- Simple local development.
- Persistent data between application restarts.
- Easy integration with SQLAlchemy.

For a larger production system, PostgreSQL with PostGIS would be a more suitable alternative.

---

## SQLAlchemy

SQLAlchemy was selected to separate the application's database layer from the rest of the application.

This also makes it easier to migrate from SQLite to PostgreSQL/PostGIS in the future without redesigning the API layer.

---

## Graceful Unsupported Geometry Handling

The assignment requires unsupported geometry types to be handled gracefully rather than causing the application to crash.

Instead of failing the entire upload, the application records the unsupported feature with:

```text
measurement_status = NOT_SUPPORTED
```

and provides an explanatory error message.

This allows supported features in the same file to continue being processed.

---

## Missing CRS Handling

The application does not automatically assume EPSG:4326 when CRS information is missing.

This decision was made to avoid returning measurements that appear valid but are actually incorrect.

If the CRS cannot be determined, the application reports that a safe metric measurement could not be calculated.

---

## SQLite vs PostGIS

PostGIS would provide stronger geospatial database capabilities and would be a better choice for a production-scale application.

However, introducing PostgreSQL/PostGIS would require additional infrastructure and configuration that is unnecessary for this assignment.

SQLite was therefore selected while keeping the database layer isolated so that PostGIS can be introduced later.

---

## Synchronous vs Background Processing

The current implementation processes uploaded files synchronously because the assignment focuses on demonstrating the complete file-processing and measurement workflow.

For very large geospatial files, synchronous processing could result in long-running HTTP requests.

A production implementation could move processing to a background task system and return a job ID that the client could use to check processing status.

### Learning

This project provided practical experience in building a geospatial backend from scratch using FastAPI, GeoPandas, Shapely, and SQLAlchemy. The main learning areas were handling KML and Shapefile data, working with different geometry types, transforming geographic CRS data into projected CRS for accurate measurements, and designing APIs for file processing and measurement retrieval. It also reinforced the importance of input validation, safe ZIP extraction, graceful error handling, and keeping file-processing logic separate from the API layer.

### Future Scope

The current implementation can be extended with asynchronous/background processing for larger files, PostGIS for scalable spatial storage and querying, support for additional geospatial formats such as GeoJSON and GeoPackage, more geometry measurements such as perimeter and centroid, configurable CRS selection for different regions, authentication and authorization, cloud object storage, and improved automated test coverage for edge cases and invalid geospatial data.
