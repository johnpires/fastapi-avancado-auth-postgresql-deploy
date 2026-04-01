from pydantic import BaseModel
from decimal import Decimal
from datetime import datetime


class OrderItemResponse(BaseModel):
    id: str
    product_id: str
    product_name: str
    price: Decimal
    quantity: int

    model_config = {"from_attributes": True}


class OrderResponse(BaseModel):
    id: str
    status: str
    total: Decimal
    items: list[OrderItemResponse]
    created_at: datetime

    model_config = {"from_attributes": True}


class OrderListResponse(BaseModel):
    orders: list[OrderResponse]
    total: int
