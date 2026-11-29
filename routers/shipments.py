from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from core.database import get_db
from schemas.shipment_schema import ShipmentCreate, ShipmentResponse
from services.logistic_service import LogisticService

router = APIRouter()


@router.post("", response_model=ShipmentResponse, status_code=201)
def receive_shipment(data: ShipmentCreate, db: Session = Depends(get_db)):
    return LogisticService.receive_shipment(db, data)


@router.get("", response_model=List[ShipmentResponse])
def list_shipments(db: Session = Depends(get_db)):
    return LogisticService.list_shipments(db)


@router.get("/damage-report")
def damage_report(db: Session = Depends(get_db)):
    return LogisticService.damage_report(db)


@router.get("/{shipment_id}", response_model=ShipmentResponse)
def get_shipment(shipment_id: int, db: Session = Depends(get_db)):
    return LogisticService.get_shipment(db, shipment_id)
