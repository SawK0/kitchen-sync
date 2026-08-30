import uuid

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.services.session_service import validate_session
from app.services.ws_manager import manager

router = APIRouter(tags=["websockets"])


@router.websocket("/ws/table/{session_token}")
async def ws_table(websocket: WebSocket, session_token: str) -> None:
    table_id = validate_session(session_token)
    if table_id is None:
        await websocket.close(code=4401)
        return

    await manager.connect_table(websocket, table_id)
    try:
        while True:
            # Customer client doesn't send anything meaningful; this just
            # keeps the connection open and detects disconnects.
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect_table(websocket, table_id)


@router.websocket("/ws/staff/{restaurant_id}")
async def ws_staff(websocket: WebSocket, restaurant_id: uuid.UUID) -> None:
    await manager.connect_kitchen(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect_kitchen(websocket)
