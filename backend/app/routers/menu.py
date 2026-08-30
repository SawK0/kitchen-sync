import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.db import get_db
from app.models.menu import MenuCategory, MenuItem
from app.schemas.menu import MenuCategoryOut, MenuItemOut

router = APIRouter(tags=["menu"])


@router.get("/menu", response_model=list[MenuCategoryOut])
def list_menu(db: Session = Depends(get_db)) -> list[MenuCategory]:
    stmt = (
        select(MenuCategory)
        .options(selectinload(MenuCategory.items))
        .order_by(MenuCategory.sort_order)
    )
    return list(db.scalars(stmt))


@router.get("/menu/items/{item_id}", response_model=MenuItemOut)
def get_menu_item(item_id: uuid.UUID, db: Session = Depends(get_db)) -> MenuItem:
    item = db.get(MenuItem, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="menu item not found")
    return item
