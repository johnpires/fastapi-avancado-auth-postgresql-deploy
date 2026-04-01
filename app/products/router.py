from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.auth.dependencies import get_current_user, require_admin
from app.auth.schemas import TokenData
from app.products.schemas import ProductCreate, ProductUpdate, ProductResponse, ProductListResponse
from app.products.service import ProductService

router = APIRouter()


@router.get("/", response_model=ProductListResponse)
async def list_products(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    category: str | None = None,
    search: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    """Lista produtos com paginação e filtros."""
    service = ProductService(db)
    return await service.list_products(page=page, per_page=per_page, category=category, search=search)


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(product_id: str, db: AsyncSession = Depends(get_db)):
    """Retorna detalhes de um produto."""
    service = ProductService(db)
    product = await service.get_by_id(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    return product


@router.post("/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def create_product(
    data: ProductCreate,
    _: TokenData = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Cria um novo produto (admin only)."""
    service = ProductService(db)
    return await service.create(data)


@router.put("/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: str,
    data: ProductUpdate,
    _: TokenData = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Atualiza um produto (admin only)."""
    service = ProductService(db)
    product = await service.update(product_id, data)
    if not product:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    return product


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(
    product_id: str,
    _: TokenData = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Remove um produto (soft delete, admin only)."""
    service = ProductService(db)
    if not await service.delete(product_id):
        raise HTTPException(status_code=404, detail="Produto não encontrado")
