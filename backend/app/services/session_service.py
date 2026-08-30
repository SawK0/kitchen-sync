import secrets
import uuid
from datetime import UTC, datetime, timedelta

from app.config import get_settings
from app.services.redis_client import get_redis

_ACTIVE_KEY = "table_active_session:{table_id}"
_SESSION_KEY = "session:{token}"


def _now() -> datetime:
    return datetime.now(UTC)


def create_or_resume_session(table_id: uuid.UUID) -> str:
    """Create a new table session, or hand back the existing one.

    A table already mid-session should keep one session, not fragment into
    two if the customer rescans the same QR code.
    """
    r = get_redis()
    settings = get_settings()

    active_key = _ACTIVE_KEY.format(table_id=table_id)
    existing_token = r.get(active_key)
    if existing_token and r.exists(_SESSION_KEY.format(token=existing_token)):
        return existing_token

    token = secrets.token_urlsafe(24)
    created_at = _now().isoformat()
    idle_ttl = timedelta(minutes=settings.session_idle_timeout_minutes)

    r.hset(
        _SESSION_KEY.format(token=token),
        mapping={"table_id": str(table_id), "created_at": created_at},
    )
    r.expire(_SESSION_KEY.format(token=token), idle_ttl)
    r.set(active_key, token, ex=idle_ttl)
    return token


def validate_session(token: str) -> uuid.UUID | None:
    """Return the table_id for a live session, refreshing its idle TTL.

    Enforces two independent expiries: a sliding idle timeout (refreshed
    here on every request) and a hard cap from creation time that can't be
    extended, so a forgotten table can't hold a session open forever.
    """
    r = get_redis()
    settings = get_settings()

    session_key = _SESSION_KEY.format(token=token)
    data = r.hgetall(session_key)
    if not data:
        return None

    created_at = datetime.fromisoformat(data["created_at"])
    hard_cap = created_at + timedelta(minutes=settings.session_hard_cap_minutes)
    if _now() >= hard_cap:
        close_session(token)
        return None

    idle_ttl = timedelta(minutes=settings.session_idle_timeout_minutes)
    remaining_to_hard_cap = hard_cap - _now()
    r.expire(session_key, min(idle_ttl, remaining_to_hard_cap))

    table_id = uuid.UUID(data["table_id"])
    r.expire(_ACTIVE_KEY.format(table_id=table_id), idle_ttl)
    return table_id


def close_session(token: str) -> None:
    """Revoke a session token immediately (payment, staff close, or expiry)."""
    r = get_redis()
    session_key = _SESSION_KEY.format(token=token)
    data = r.hgetall(session_key)
    if data:
        r.delete(_ACTIVE_KEY.format(table_id=data["table_id"]))
    r.delete(session_key)
