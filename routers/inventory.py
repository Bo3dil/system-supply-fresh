from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from core.database import get_db
from routers.auth import get_current_user, require_roles
from schemas.product_schema import ProductCreate, ProductResponse
from services.inventory_service import InventoryService

router = APIRouter()


@router.post("/products", response_model=ProductResponse, status_code=201,
             dependencies=[Depends(require_roles("admin", "manager"))])
def register_product(product: ProductCreate, db: Session = Depends(get_db)):
    return InventoryService.register_product(db, product)


@router.post("/products/{product_id}/audit",
             dependencies=[Depends(get_current_user)])
def audit_product(product_id: int, current_temp: float, db: Session = Depends(get_db)):
    return InventoryService.audit_storage_conditions(db, product_id, current_temp)
