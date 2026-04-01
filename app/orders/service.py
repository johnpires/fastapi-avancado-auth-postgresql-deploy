from decimal import Decimal
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.orders.models import Order, OrderItem
from app.cart.models import CartItem
from app.products.models import Product


class OrderService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_from_cart(self, user_id: str) -> Order:
        """Cria um pedido a partir do carrinho do usuário."""
        # Buscar itens do carrinho
        result = await self.db.execute(
            select(CartItem)
            .where(CartItem.user_id == user_id)
            .options(selectinload(CartItem.product))
        )
        cart_items = result.scalars().all()

        if not cart_items:
            raise ValueError("Carrinho vazio")

        # Calcular total e criar order items
        total = Decimal("0")
        order_items = []
        for item in cart_items:
            if item.product.stock < item.quantity:
                raise ValueError(f"Estoque insuficiente para {item.product.name}")

            subtotal = item.product.price * item.quantity
            total += subtotal

            order_items.append(
                OrderItem(
                    product_id=item.product_id,
                    product_name=item.product.name,
                    price=item.product.price,
                    quantity=item.quantity,
                )
            )

            # Decrementar estoque
            item.product.stock -= item.quantity

        # Criar pedido
        order = Order(user_id=user_id, total=total, items=order_items)
        self.db.add(order)

        # Limpar carrinho
        for item in cart_items:
            await self.db.delete(item)

        await self.db.flush()
        return order

    async def get_by_id(self, order_id: str, user_id: str) -> Order | None:
        result = await self.db.execute(
            select(Order)
            .where(Order.id == order_id, Order.user_id == user_id)
            .options(selectinload(Order.items))
        )
        return result.scalar_one_or_none()

    async def list_orders(self, user_id: str) -> list[Order]:
        result = await self.db.execute(
            select(Order)
            .where(Order.user_id == user_id)
            .options(selectinload(Order.items))
            .order_by(Order.created_at.desc())
        )
        return result.scalars().all()

    async def cancel(self, order_id: str, user_id: str) -> Order | None:
        order = await self.get_by_id(order_id, user_id)
        if not order:
            return None
        if order.status != "PENDING":
            raise ValueError("Apenas pedidos pendentes podem ser cancelados")

        # Devolver estoque
        for item in order.items:
            result = await self.db.execute(
                select(Product).where(Product.id == item.product_id)
            )
            product = result.scalar_one_or_none()
            if product:
                product.stock += item.quantity

        order.status = "CANCELLED"
        return order
