import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class FileRecord(Base):
    __tablename__ = "files"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )

    filename: Mapped[str] = mapped_column(String(255))
    file_type: Mapped[str] = mapped_column(String(20))
    content_type: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    feature_count: Mapped[int] = mapped_column(Integer, default=0)

    crs: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    measurement_crs: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="PROCESSING",
    )

    error_message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
    )

    features: Mapped[list["FeatureRecord"]] = relationship(
        back_populates="file",
        cascade="all, delete-orphan",
    )


class FeatureRecord(Base):
    __tablename__ = "features"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    file_id: Mapped[str] = mapped_column(
        ForeignKey("files.id"),
        index=True,
    )

    feature_index: Mapped[int] = mapped_column(Integer)

    geometry_type: Mapped[str] = mapped_column(String(100))

    geometry: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    crs: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    properties: Mapped[str] = mapped_column(
        Text,
        default="{}",
    )

    measurement_type: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    measurement_value: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    measurement_unit: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    measurement_status: Mapped[str] = mapped_column(
        String(50),
        default="NOT_PROCESSED",
    )

    measurement_error: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    file: Mapped["FileRecord"] = relationship(
        back_populates="features",
    )