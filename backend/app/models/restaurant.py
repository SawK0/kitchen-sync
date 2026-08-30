import uuid
from datetime import datetime

from sqlalchemy import ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


class Restaurant(Base):
    __tablename__ = "restaurants"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str]
    address: Mapped[str | None]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

    tables: Mapped[list["Table"]] = relationship(back_populates="restaurant")


class Table(Base):
    __tablename__ = "tables"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    restaurant_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("restaurants.id", ondelete="CASCADE")
    )
    label: Mapped[str]
    # Opaque token embedded in the table's QR code; never expose the raw id.
    qr_token: Mapped[str] = mapped_column(unique=True, index=True)

    restaurant: Mapped["Restaurant"] = relationship(back_populates="tables")
