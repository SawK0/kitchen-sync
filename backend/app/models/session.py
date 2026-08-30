import uuid
from datetime import datetime

from sqlalchemy import Enum, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base
from app.models.enums import TableSessionStatus


class TableSession(Base):
    """Durable audit record of a table session.

    The live/authoritative copy used for request-time validation lives in
    Redis (`session:{token} -> table_id`, TTL-based sliding expiry). This row
    is the Postgres-side record kept for history once a session closes.
    """

    __tablename__ = "table_sessions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    table_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("tables.id", ondelete="CASCADE")
    )
    token: Mapped[str] = mapped_column(unique=True, index=True)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    expires_at: Mapped[datetime]
    status: Mapped[TableSessionStatus] = mapped_column(
        Enum(TableSessionStatus, name="table_session_status"),
        default=TableSessionStatus.active,
    )
