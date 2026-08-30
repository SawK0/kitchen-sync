import uuid

from fastapi import Header, HTTPException

from app.services.session_service import validate_session


def require_table_session(x_session_token: str = Header(...)) -> uuid.UUID:
    table_id = validate_session(x_session_token)
    if table_id is None:
        raise HTTPException(status_code=401, detail="invalid or expired session")
    return table_id
