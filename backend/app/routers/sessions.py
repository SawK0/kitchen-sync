from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.restaurant import Table
from app.schemas.session import SessionCreateRequest, SessionOut
from app.services.session_service import close_session, create_or_resume_session

router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.post("", response_model=SessionOut)
def create_session(
    payload: SessionCreateRequest, db: Session = Depends(get_db)
) -> SessionOut:
    table = db.scalar(select(Table).where(Table.qr_token == payload.qr_token))
    if table is None:
        raise HTTPException(status_code=404, detail="unknown QR code")

    token = create_or_resume_session(table.id)
    return SessionOut(session_token=token)


@router.post("/{session_token}/close", status_code=204)
def close(session_token: str) -> None:
    """Staff-triggered close, e.g. once a table's bill has been paid."""
    close_session(session_token)
