from decimal import Decimal
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.cart.models import CartItem
from app.cart.schemas import CartItemAdd, CartItemUpdate, CartItemResponse, CartResponse
from app.products.models import Product


class CartService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_cart(self, user_id: str) -> CartResponse:
        result = await self.db.execute(
            select(CartItem)
            .where(CartItem.user_id == user_id)
            .options(selectinload(CartItem.product))
        )
        items = result.scalars().all()

        cart_items = []
        total = Decimal("0")
        for item in items:
            subtotal = item.product.price * item.quantity
            total += subtotal
            cart_items.append(
                CartItemResponse(
                    id=item.id,
                    product_id=item.product_id,
                    product_name=item.product.name,
                    product_price=item.product.price,
                    quantity=item.quantity,
                    subtotal=subtotal,
                )
            )

        return CartResponse(items=cart_items, total=total, items_count=len(cart_items))

    async def add_item(self, user_id: str, data: CartItemAdd) -> CartItem:
        # Verificar se produto existe e tem estoque
        product = await self.db.execute(
            select(Product).where(Product.id == data.product_id, Product.active == True)
        )
        product = product.scalar_one_or_none()
        if not product:
            raise ValueError("Produto não encontrado")
        if product.stock < data.quantity:
            raise ValueError("Estoque insuficiente")

        # Verificar se já existe no carrinho
        existing = await self.db.execute(
            select(CartItem).where(
                CartItem.user_id == user_id, CartItem.product_id == data.product_id
            )
        )
        existing = existing.scalar_one_or_none()

        if existing:
            existing.quantity += data.quantity
            return existing

        cart_item = CartItem(
            user_id=user_id, product_id=data.product_id, quantity=data.quantity
        )
        self.db.add(cart_item)
        await self.db.flush()
        return cart_item

    async def update_item(self, user_id: str, item_id: str, data: CartItemUpdate) -> CartItem | None:
        result = await self.db.execute(
            select(CartItem).where(CartItem.id == item_id, CartItem.user_id == user_id)
        )
        item = result.scalar_one_or_none()
        if not item:
            return None
        item.quantity = data.quantity
        return item

    async def remove_item(self, user_id: str, item_id: str) -> bool:
        result = await self.db.execute(
            select(CartItem).where(CartItem.id == item_id, CartItem.user_id == user_id)
        )
        item = result.scalar_one_or_none()
        if not item:
            return False
        await self.db.delete(item)
        return True

    async def clear_cart(self, user_id: str) -> None:
        await self.db.execute(delete(CartItem).where(CartItem.user_id == user_id))
