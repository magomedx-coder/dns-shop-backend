from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app import crud, models, schemas
from app.auth import get_current_user
from app.db import get_db

router = APIRouter(prefix="/cart", tags=["Cart"])


@router.post("/add", response_model=schemas.CartItemOut, status_code=status.HTTP_201_CREATED)
async def add_to_cart(
    data: schemas.CartAddIn,
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    product = await crud.get_product(db, data.product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    item = await crud.add_to_cart(db, current_user.id, data.product_id, data.quantity)
    product = await crud.get_product(db, item.product_id)
    return {
        "id": item.id,
        "product_id": item.product_id,
        "quantity": item.quantity,
        "product_title": product.title,
        "price": product.price,
        "line_total": product.price * item.quantity,
    }


@router.get("", response_model=list[schemas.CartItemOut])
async def get_cart(
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    items = await crud.get_cart(db, current_user.id)
    response = []
    for item in items:
        response.append(
            {
                "id": item.id,
                "product_id": item.product_id,
                "quantity": item.quantity,
                "product_title": item.product.title,
                "price": item.product.price,
                "line_total": item.product.price * item.quantity,
            }
        )
    return response


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_cart_item(
    item_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    item = await crud.get_cart_item(db, current_user.id, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Cart item not found")

    await crud.delete_cart_item(db, item)
    return None