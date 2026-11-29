from datetime import datetime
from pydantic import BaseModel, Field


class ProductCreate(BaseModel):
    sku: str = Field(min_length=1)
    name: str = Field(min_length=1)
    category: str
    quantity: int = Field(default=0, ge=0)
    max_temperature: float
    expiry_date: datetime


class ProductResponse(ProductCreate):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}
