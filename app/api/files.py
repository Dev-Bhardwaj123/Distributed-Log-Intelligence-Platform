import json
from pathlib import Path

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    UploadFile,
    status,
)
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import FeatureRecord, FileRecord
from app.schemas import (
    FileResponse,
    MeasurementsResponse,
)
from app.services.file_service import (
    read_geospatial_file,
    validate_upload_extension,
)
from app.services.geospatial import process_geodataframe


router = APIRouter(
    prefix="/api/files",
    tags=["Files"],
)


@router.post(
    "/",
    response_model=FileResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_file(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is required.",
        )

    try:
        file_type = validate_upload_extension(
            file.filename
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )

    content = await file.read()

    max_size = settings.max_upload_size_mb * 1024 * 1024

    if len(content) > max_size:
        raise HTTPException(
            status_code=413,
            detail=(
                f"File exceeds the maximum allowed size "
                f"of {settings.max_upload_size_mb} MB."
            ),
        )

    upload_directory = Path(settings.upload_dir)
    upload_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    file_record = FileRecord(
        filename=file.filename,
        file_type=file_type,
        content_type=file.content_type,
        status="PROCESSING",
    )

    db.add(file_record)
    db.commit()
    db.refresh(file_record)

    file_path = (
        upload_directory / file_record.id
    ).with_suffix(
        Path(file.filename).suffix.lower()
    )

    file_path.write_bytes(content)

    try:
        gdf = read_geospatial_file(
            file_path,
            file_type,
        )

        processed = process_geodataframe(gdf)

        file_record.feature_count = len(
            processed["features"]
        )

        file_record.crs = processed["source_crs"]

        file_record.measurement_crs = (
            processed["measurement_crs"]
        )

        file_record.status = "COMPLETED"

        for feature in processed["features"]:
            feature_record = FeatureRecord(
                file_id=file_record.id,
                feature_index=feature["feature_id"],
                geometry_type=feature["geometry_type"],
                geometry=json.dumps(
                    feature["geometry"]
                )
                if feature["geometry"] is not None
                else None,
                crs=feature["crs"],
                properties=json.dumps(
                    feature["properties"]
                ),
                measurement_type=feature[
                    "measurement_type"
                ],
                measurement_value=feature[
                    "measurement_value"
                ],
                measurement_unit=feature[
                    "measurement_unit"
                ],
                measurement_status=feature[
                    "measurement_status"
                ],
                measurement_error=feature[
                    "measurement_error"
                ],
            )

            db.add(feature_record)

        db.commit()

    except Exception as exc:
        db.rollback()

        file_record.status = "FAILED"
        file_record.error_message = str(exc)

        db.add(file_record)
        db.commit()

        raise HTTPException(
            status_code=422,
            detail=(
                "The uploaded geospatial file could not "
                f"be processed: {exc}"
            ),
        )

    finally:
        if file_path.exists():
            file_path.unlink()

    db.refresh(file_record)

    return file_record


@router.get(
    "/{file_id}/",
    response_model=FileResponse,
)
def get_file(
    file_id: str,
    db: Session = Depends(get_db),
):
    file_record = (
        db.query(FileRecord)
        .filter(FileRecord.id == file_id)
        .first()
    )

    if file_record is None:
        raise HTTPException(
            status_code=404,
            detail="File not found.",
        )

    return file_record


@router.get(
    "/{file_id}/measurements/",
    response_model=MeasurementsResponse,
)
def get_measurements(
    file_id: str,
    db: Session = Depends(get_db),
):
    file_record = (
        db.query(FileRecord)
        .filter(FileRecord.id == file_id)
        .first()
    )

    if file_record is None:
        raise HTTPException(
            status_code=404,
            detail="File not found.",
        )

    features = (
        db.query(FeatureRecord)
        .filter(
            FeatureRecord.file_id == file_id
        )
        .order_by(
            FeatureRecord.feature_index
        )
        .all()
    )

    response_features = []

    for feature in features:
        response_features.append(
            {
                "feature_id": feature.feature_index,
                "geometry_type": feature.geometry_type,
                "geometry": (
                    json.loads(feature.geometry)
                    if feature.geometry
                    else None
                ),
                "crs": feature.crs,
                "properties": json.loads(
                    feature.properties
                ),
                "measurement_type": (
                    feature.measurement_type
                ),
                "measurement_value": (
                    feature.measurement_value
                ),
                "measurement_unit": (
                    feature.measurement_unit
                ),
                "measurement_status": (
                    feature.measurement_status
                ),
                "measurement_error": (
                    feature.measurement_error
                ),
            }
        )

    return {
        "file_id": file_record.id,
        "filename": file_record.filename,
        "count": len(response_features),
        "measurement_crs": (
            file_record.measurement_crs
        ),
        "features": response_features,
    }