import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from core.database import Base, get_db
from main import app
from models import product, shipment, user

engine = create_engine("sqlite:///./test.db", connect_args={"check_same_thread": False})
TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture()
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


def make_headers(client, username, role):
    client.post("/api/auth/register", json={"username": username, "password": "123456", "role": role})
    r = client.post("/api/auth/login", json={"username": username, "password": "123456"})
    return {"Authorization": "Bearer " + r.json()["access_token"]}


@pytest.fixture()
def manager_headers(client):
    return make_headers(client, "manager1", "manager")


@pytest.fixture()
def staff_headers(client):
    return make_headers(client, "staff1", "staff")
