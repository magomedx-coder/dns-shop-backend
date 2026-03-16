from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app import crud, models, schemas
from app.auth import get_current_user
from app.db import get_db

router = APIRouter(tags=["Products & Categories"])


@router.post("/categories", response_model=schemas.CategoryOut, status_code=status.HTTP_201_CREATED)
async def create_category(
    data: schemas.CategoryCreate,
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    _ = current_user
    return await crud.create_category(db, data.name)


@router.get("/categories", response_model=list[schemas.CategoryOut])
async def get_categories(db: AsyncSession = Depends(get_db)):
    return await crud.list_categories(db)


@router.get("/categories/{category_id}", response_model=schemas.CategoryOut)
async def get_category(category_id: int, db: AsyncSession = Depends(get_db)):
    category = await crud.get_category(db, category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return category


@router.post("/products", response_model=schemas.ProductOut, status_code=status.HTTP_201_CREATED)
async def create_product(
    data: schemas.ProductCreate,
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    _ = current_user
    category = await crud.get_category(db, data.category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    return await crud.create_product(db, data)


@router.get("/products", response_model=list[schemas.ProductOut])
async def get_products(
    category_id: int | None = Query(default=None),
    q: str | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
):
    return await crud.list_products(db, category_id=category_id, q=q)


@router.get("/products/{product_id}", response_model=schemas.ProductOut)
async def get_product(product_id: int, db: AsyncSession = Depends(get_db)):
    product = await crud.get_product(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product