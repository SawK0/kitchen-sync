from pydantic import BaseModel


class SessionCreateRequest(BaseModel):
    qr_token: str


class SessionOut(BaseModel):
    session_token: str
