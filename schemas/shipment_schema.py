from datetime import datetime
from pydantic import BaseModel, Field


class ShipmentCreate(BaseModel):
    tracking_number: str = Field(min_length=1)
    product_id: int
    quantity: int = Field(gt=0)
    origin: str = Field(min_length=1)
    destination: str = Field(min_length=1)
    arrival_temp: float


class ShipmentResponse(ShipmentCreate):
    id: int
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}
