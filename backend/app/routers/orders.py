import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.db import get_db
from app.models.enums import OrderStatus
from app.models.order import Order, OrderItem, OrderStatusLog
from app.routers.deps import require_table_session
from app.schemas.order import OrderCreate, OrderOut, OrderStatusUpdate
from app.services.ws_manager import manager

router = APIRouter(tags=["orders"])


def _load(db: Session, order_id: uuid.UUID) -> Order:
    stmt = (
        select(Order).where(Order.id == order_id).options(selectinload(Order.items))
    )
    order = db.scalar(stmt)
    if order is None:
        raise HTTPException(status_code=404, detail="order not found")
    return order


@router.post("/orders", response_model=OrderOut)
async def create_order(
    payload: OrderCreate,
    table_id: uuid.UUID = Depends(require_table_session),
    db: Session = Depends(get_db),
) -> Order:
    order = Order(table_id=table_id)
    order.items = [
        OrderItem(
            menu_item_id=item.menu_item_id, quantity=item.quantity, notes=item.notes
        )
        for item in payload.items
    ]
    db.add(order)
    db.commit()
    db.refresh(order)

    await manager.broadcast_kitchen(
        {"type": "order_created", "order_id": str(order.id), "table_id": str(table_id)}
    )
    return order


@router.get("/orders/{order_id}", response_model=OrderOut)
def get_order(order_id: uuid.UUID, db: Session = Depends(get_db)) -> Order:
    return _load(db, order_id)


@router.get("/orders", response_model=list[OrderOut])
def list_orders(
    status: OrderStatus | None = None, db: Session = Depends(get_db)
) -> list[Order]:
    """Staff kitchen queue — filter by status, e.g. ?status=pending."""
    stmt = select(Order).options(selectinload(Order.items))
    if status is not None:
        stmt = stmt.where(Order.status == status)
    return list(db.scalars(stmt))


@router.patch("/orders/{order_id}/status", response_model=OrderOut)
async def update_status(
    order_id: uuid.UUID, payload: OrderStatusUpdate, db: Session = Depends(get_db)
) -> Order:
    order = _load(db, order_id)
    order.status = payload.status
    db.add(OrderStatusLog(order_id=order.id, status=payload.status))
    db.commit()
    db.refresh(order)

    message = {
        "type": "order_status_changed",
        "order_id": str(order.id),
        "status": order.status.value,
    }
    await manager.broadcast_kitchen(message)
    await manager.broadcast_table(order.table_id, message)
    return order


@router.patch("/orders/{order_id}/items", response_model=OrderOut)
def edit_order_items(
    order_id: uuid.UUID,
    payload: OrderCreate,
    table_id: uuid.UUID = Depends(require_table_session),
    db: Session = Depends(get_db),
) -> Order:
    """Customer edits their own order — only allowed before staff confirms it.

    Once status flips past `pending`, the kitchen may already be acting on
    it, so further changes have to go through staff instead of a silent
    customer-side edit.
    """
    order = _load(db, order_id)
    if order.table_id != table_id:
        raise HTTPException(status_code=403, detail="not your order")
    if order.status != OrderStatus.pending:
        raise HTTPException(
            status_code=409, detail="order already confirmed, ask staff to edit it"
        )

    order.items = [
        OrderItem(
            menu_item_id=item.menu_item_id, quantity=item.quantity, notes=item.notes
        )
        for item in payload.items
    ]
    db.commit()
    db.refresh(order)
    return order
