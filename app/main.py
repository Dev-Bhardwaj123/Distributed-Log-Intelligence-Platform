from fastapi import FastAPI

from app.api.files import router as files_router
from app.config import settings
from app.database import init_db


app = FastAPI(
    title=settings.app_name,
    description=(
        "API for uploading KML and zipped Shapefile "
        "data and calculating geospatial measurements."
    ),
    version="1.0.0",
)


@app.on_event("startup")
def startup():
    init_db()


@app.get("/health")
def health():
    return {"status": "ok"}


app.include_router(files_router)