from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.auth.dependencies import get_current_user
from app.auth.schemas import TokenData
from app.cart.schemas import CartItemAdd, CartItemUpdate, CartResponse
from app.cart.service import CartService

router = APIRouter()


@router.get("/", response_model=CartResponse)
async def get_cart(
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retorna o carrinho do usuário."""
    service = CartService(db)
    return await service.get_cart(current_user.user_id)


@router.post("/items", status_code=status.HTTP_201_CREATED)
async def add_to_cart(
    data: CartItemAdd,
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Adiciona um item ao carrinho."""
    service = CartService(db)
    try:
        await service.add_item(current_user.user_id, data)
        return {"message": "Item adicionado ao carrinho"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/items/{item_id}")
async def update_cart_item(
    item_id: str,
    data: CartItemUpdate,
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Atualiza a quantidade de um item no carrinho."""
    service = CartService(db)
    item = await service.update_item(current_user.user_id, item_id, data)
    if not item:
        raise HTTPException(status_code=404, detail="Item não encontrado no carrinho")
    return {"message": "Quantidade atualizada"}


@router.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_cart_item(
    item_id: str,
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Remove um item do carrinho."""
    service = CartService(db)
    if not await service.remove_item(current_user.user_id, item_id):
        raise HTTPException(status_code=404, detail="Item não encontrado no carrinho")


@router.delete("/", status_code=status.HTTP_204_NO_CONTENT)
async def clear_cart(
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Limpa o carrinho do usuário."""
    service = CartService(db)
    await service.clear_cart(current_user.user_id)
