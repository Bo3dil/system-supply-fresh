from fastapi import FastAPI
from core.database import engine, Base
from models import product, shipment, user
from routers import auth, inventory, shipments

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="FreshSupply Core Workflow System",
    description="FreshSupply Core Workflow System",
    version="1.0.0"
)

app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(inventory.router, prefix="/api/inventory", tags=["Inventory"])
app.include_router(shipments.router, prefix="/api/shipments", tags=["Shipments"])


@app.get("/")
def read_root():
    return {"message": "Welcome to Core FreshSupply"}
