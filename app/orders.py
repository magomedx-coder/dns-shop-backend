from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app import crud, models, schemas
from app.auth import get_current_user
from app.db import get_db

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.post("/checkout", response_model=schemas.OrderOut, status_code=status.HTTP_201_CREATED)
async def checkout(
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    order = await crud.checkout(db, current_user.id)
    if not order:
        raise HTTPException(status_code=400, detail="Cart is empty")

    order_full = await crud.get_order(db, current_user.id, order.id)
    return order_full


@router.get("", response_model=list[schemas.OrderOut])
async def get_orders(
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return await crud.list_orders(db, current_user.id)


@router.get("/{order_id}", response_model=schemas.OrderOut)
async def get_order(
    order_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    order = await crud.get_order(db, current_user.id, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order