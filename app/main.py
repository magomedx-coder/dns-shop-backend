from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app import crud, models, schemas
from app.auth import create_access_token, get_current_user, hash_password, verify_password
from app.db import engine, get_db

app = FastAPI(title="DNS Study Shop")


@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(models.Base.metadata.create_all)


@app.get("/health")
async def health():
    return {"ok": True}


@app.post("/register", response_model=schemas.UserOut, status_code=status.HTTP_201_CREATED)
async def register(data: schemas.UserRegister, db: AsyncSession = Depends(get_db)):
    existing = await crud.get_user_by_email(db, data.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    user = await crud.create_user(db, data.email, hash_password(data.password))
    return user


@app.post("/login", response_model=schemas.TokenOut)
async def login(data: schemas.LoginIn, db: AsyncSession = Depends(get_db)):
    user = await crud.get_user_by_email(db, data.email)
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token(user.id)
    return {"access_token": token, "token_type": "bearer"}


@app.get("/me", response_model=schemas.UserOut)
async def me(current_user: models.User = Depends(get_current_user)):
    return current_user


@app.post("/categories", response_model=schemas.CategoryOut, status_code=status.HTTP_201_CREATED)
async def create_category(
    data: schemas.CategoryCreate,
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    _ = current_user
    return await crud.create_category(db, data.name)


@app.get("/categories", response_model=list[schemas.CategoryOut])
async def get_categories(db: AsyncSession = Depends(get_db)):
    return await crud.list_categories(db)


@app.get("/categories/{category_id}", response_model=schemas.CategoryOut)
async def get_category(category_id: int, db: AsyncSession = Depends(get_db)):
    category = await crud.get_category(db, category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return category


@app.post("/products", response_model=schemas.ProductOut, status_code=status.HTTP_201_CREATED)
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


@app.get("/products", response_model=list[schemas.ProductOut])
async def get_products(
    category_id: int | None = Query(default=None),
    q: str | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
):
    return await crud.list_products(db, category_id=category_id, q=q)


@app.get("/products/{product_id}", response_model=schemas.ProductOut)
async def get_product(product_id: int, db: AsyncSession = Depends(get_db)):
    product = await crud.get_product(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.post("/cart/add", response_model=schemas.CartItemOut, status_code=status.HTTP_201_CREATED)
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


@app.get("/cart", response_model=list[schemas.CartItemOut])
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


@app.delete("/cart/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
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


@app.post("/orders/checkout", response_model=schemas.OrderOut, status_code=status.HTTP_201_CREATED)
async def checkout(
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    order = await crud.checkout(db, current_user.id)
    if not order:
        raise HTTPException(status_code=400, detail="Cart is empty")

    order_full = await crud.get_order(db, current_user.id, order.id)
    return order_full


@app.get("/orders", response_model=list[schemas.OrderOut])
async def get_orders(
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return await crud.list_orders(db, current_user.id)


@app.get("/orders/{order_id}", response_model=schemas.OrderOut)
async def get_order(
    order_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    order = await crud.get_order(db, current_user.id, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order
