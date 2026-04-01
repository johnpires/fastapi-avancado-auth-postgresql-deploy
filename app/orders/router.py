from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.auth.dependencies import get_current_user
from app.auth.schemas import TokenData
from app.orders.schemas import OrderResponse
from app.orders.service import OrderService

router = APIRouter()


@router.post("/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def create_order(
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Cria um pedido a partir do carrinho."""
    service = OrderService(db)
    try:
        return await service.create_from_cart(current_user.user_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/", response_model=list[OrderResponse])
async def list_orders(
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Lista pedidos do usuário."""
    service = OrderService(db)
    return await service.list_orders(current_user.user_id)


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: str,
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retorna detalhes de um pedido."""
    service = OrderService(db)
    order = await service.get_by_id(order_id, current_user.user_id)
    if not order:
        raise HTTPException(status_code=404, detail="Pedido não encontrado")
    return order


@router.patch("/{order_id}/cancel", response_model=OrderResponse)
async def cancel_order(
    order_id: str,
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Cancela um pedido pendente."""
    service = OrderService(db)
    try:
        order = await service.cancel(order_id, current_user.user_id)
        if not order:
            raise HTTPException(status_code=404, detail="Pedido não encontrado")
        return order
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
