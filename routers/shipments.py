from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from core.database import get_db
from routers.auth import get_current_user, require_roles
from schemas.shipment_schema import ShipmentCreate, ShipmentResponse
from services.logistic_service import LogisticService

router = APIRouter()


@router.post("", response_model=ShipmentResponse, status_code=201,
             dependencies=[Depends(require_roles("admin", "manager"))])
def receive_shipment(data: ShipmentCreate, db: Session = Depends(get_db)):
    return LogisticService.receive_shipment(db, data)


@router.get("", response_model=List[ShipmentResponse],
            dependencies=[Depends(get_current_user)])
def list_shipments(db: Session = Depends(get_db)):
    return LogisticService.list_shipments(db)


@router.get("/damage-report",
            dependencies=[Depends(require_roles("admin", "manager"))])
def damage_report(db: Session = Depends(get_db)):
    return LogisticService.damage_report(db)


@router.get("/{shipment_id}", response_model=ShipmentResponse,
            dependencies=[Depends(get_current_user)])
def get_shipment(shipment_id: int, db: Session = Depends(get_db)):
    return LogisticService.get_shipment(db, shipment_id)
