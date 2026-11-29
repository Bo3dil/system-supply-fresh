from sqlalchemy.orm import Session
from fastapi import HTTPException

from models.product import ProductModel
from models.shipment import ShipmentModel
from schemas.shipment_schema import ShipmentCreate


class LogisticService:

    @staticmethod
    def receive_shipment(db: Session, data: ShipmentCreate):
        product = db.query(ProductModel).filter(ProductModel.id == data.product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail="Product not found.")
        existing = db.query(ShipmentModel).filter(ShipmentModel.tracking_number == data.tracking_number).first()
        if existing:
            raise HTTPException(status_code=400, detail="Tracking number already registered.")
        shipment_status = "RECEIVED"
        if data.arrival_temp > product.max_temperature:
            shipment_status = "DAMAGED"
        shipment = ShipmentModel(
            tracking_number=data.tracking_number,
            product_id=data.product_id,
            quantity=data.quantity,
            origin=data.origin,
            destination=data.destination,
            arrival_temp=data.arrival_temp,
            status=shipment_status,
        )
        db.add(shipment)
        db.commit()
        db.refresh(shipment)
        return shipment

    @staticmethod
    def get_shipment(db: Session, shipment_id: int):
        shipment = db.query(ShipmentModel).filter(ShipmentModel.id == shipment_id).first()
        if not shipment:
            raise HTTPException(status_code=404, detail="Shipment not found.")
        return shipment

    @staticmethod
    def list_shipments(db: Session):
        return db.query(ShipmentModel).all()

    @staticmethod
    def damage_report(db: Session):
        shipments = db.query(ShipmentModel).all()
        damaged = [s for s in shipments if s.status == "DAMAGED"]
        total = len(shipments)
        rate = round(len(damaged) / total * 100, 1) if total else 0.0
        return {
            "total_shipments": total,
            "damaged_count": len(damaged),
            "damage_rate_percent": rate,
            "damaged_shipments": [
                {
                    "id": s.id,
                    "tracking_number": s.tracking_number,
                    "product_id": s.product_id,
                    "quantity": s.quantity,
                    "arrival_temp": s.arrival_temp,
                }
                for s in damaged
            ],
        }
