from datetime import datetime

from pydantic import BaseModel, ConfigDict


class FileResponse(BaseModel):
    id: str
    filename: str
    feature_count: int
    crs: str | None
    measurement_crs: str | None
    status: str
    error_message: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class FeatureMeasurementResponse(BaseModel):
    feature_id: int
    geometry_type: str
    geometry: dict | None
    crs: str | None
    properties: dict

    measurement_type: str | None
    measurement_value: float | None
    measurement_unit: str | None

    measurement_status: str
    measurement_error: str | None


class MeasurementsResponse(BaseModel):
    file_id: str
    filename: str
    count: int
    measurement_crs: str | None
    features: list[FeatureMeasurementResponse]