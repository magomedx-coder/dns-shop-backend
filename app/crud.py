from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app import models


async def get_user_by_email(db: AsyncSession, email: str):
    result = await db.execute(select(models.User).where(models.User.email == email))
    return result.scalar_one_or_none()


async def create_user(db: AsyncSession, email: str, password_hash: str):
    user = models.User(email=email, password_hash=password_hash)
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def create_category(db: AsyncSession, name: str):
    category = models.Category(name=name)
    db.add(category)
    await db.commit()
    await db.refresh(category)
    return category


async def list_categories(db: AsyncSession):
    result = await db.execute(select(models.Category).order_by(models.Category.id))
    return result.scalars().all()


async def get_category(db: AsyncSession, category_id: int):
    result = await db.execute(select(models.Category).where(models.Category.id == category_id))
    return result.scalar_one_or_none()


async def create_product(db: AsyncSession, data):
    product = models.Product(
        title=data.title,
        description=data.description,
        price=data.price,
        category_id=data.category_id,
    )
    db.add(product)
    await db.commit()
    await db.refresh(product)
    return product


async def get_product(db: AsyncSession, product_id: int):
    result = await db.execute(select(models.Product).where(models.Product.id == product_id))
    return result.scalar_one_or_none()


async def list_products(db: AsyncSession, category_id: int | None = None, q: str | None = None):
    query = select(models.Product).order_by(models.Product.id)
    if category_id:
        query = query.where(models.Product.category_id == category_id)
    if q:
        query = query.where(models.Product.title.ilike(f"%{q}%"))

    result = await db.execute(query)
    return result.scalars().all()


async def add_to_cart(db: AsyncSession, user_id: int, product_id: int, quantity: int):
    result = await db.execute(
        select(models.CartItem).where(
            models.CartItem.user_id == user_id,
            models.CartItem.product_id == product_id,
        )
    )
    item = result.scalar_one_or_none()

    if item:
        item.quantity += quantity
    else:
        item = models.CartItem(user_id=user_id, product_id=product_id, quantity=quantity)
        db.add(item)

    await db.commit()
    await db.refresh(item)
    return item


async def get_cart(db: AsyncSession, user_id: int):
    result = await db.execute(
        select(models.CartItem)
        .where(models.CartItem.user_id == user_id)
        .options(selectinload(models.CartItem.product))
        .order_by(models.CartItem.id)
    )
    return result.scalars().all()


async def get_cart_item(db: AsyncSession, user_id: int, item_id: int):
    result = await db.execute(
        select(models.CartItem).where(models.CartItem.id == item_id, models.CartItem.user_id == user_id)
    )
    return result.scalar_one_or_none()


async def delete_cart_item(db: AsyncSession, item):
    await db.delete(item)
    await db.commit()


async def checkout(db: AsyncSession, user_id: int):
    cart_items = await get_cart(db, user_id)
    if not cart_items:
        return None

    total = Decimal("0")
    for item in cart_items:
        total += Decimal(item.product.price) * item.quantity

    order = models.Order(user_id=user_id, total=total)
    db.add(order)
    await db.flush()

    for item in cart_items:
        order_item = models.OrderItem(
            order_id=order.id,
            product_id=item.product_id,
            title_snapshot=item.product.title,
            price_snapshot=item.product.price,
            quantity=item.quantity,
        )
        db.add(order_item)
        await db.delete(item)

    await db.commit()
    await db.refresh(order)
    return order


async def list_orders(db: AsyncSession, user_id: int):
    result = await db.execute(
        select(models.Order)
        .where(models.Order.user_id == user_id)
        .options(selectinload(models.Order.items))
        .order_by(models.Order.id.desc())
    )
    return result.scalars().all()


async def get_order(db: AsyncSession, user_id: int, order_id: int):
    result = await db.execute(
        select(models.Order)
        .where(models.Order.id == order_id, models.Order.user_id == user_id)
        .options(selectinload(models.Order.items))
    )
    return result.scalar_one_or_none()
