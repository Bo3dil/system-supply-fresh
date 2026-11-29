PRODUCT = {
    "sku": "MILK-001",
    "name": "Fresh Milk",
    "category": "Dairy",
    "quantity": 50,
    "max_temperature": 4.0,
    "expiry_date": "2026-12-31T00:00:00",
}


def test_register_product(client, manager_headers):
    r = client.post("/api/inventory/products", json=PRODUCT, headers=manager_headers)
    assert r.status_code == 201
    assert r.json()["sku"] == "MILK-001"


def test_duplicate_sku_rejected(client, manager_headers):
    client.post("/api/inventory/products", json=PRODUCT, headers=manager_headers)
    r = client.post("/api/inventory/products", json=PRODUCT, headers=manager_headers)
    assert r.status_code == 400


def test_audit_alert_when_too_hot(client, manager_headers):
    client.post("/api/inventory/products", json=PRODUCT, headers=manager_headers)
    r = client.post("/api/inventory/products/1/audit", params={"current_temp": 8}, headers=manager_headers)
    assert r.status_code == 200
    assert r.json()["status"] == "ALERT"


def test_audit_normal_when_cold_enough(client, manager_headers):
    client.post("/api/inventory/products", json=PRODUCT, headers=manager_headers)
    r = client.post("/api/inventory/products/1/audit", params={"current_temp": 3}, headers=manager_headers)
    assert r.json()["status"] == "NORMAL"


def test_negative_quantity_rejected(client, manager_headers):
    bad = dict(PRODUCT, quantity=-5)
    r = client.post("/api/inventory/products", json=bad, headers=manager_headers)
    assert r.status_code == 422


def test_audit_unknown_product(client, manager_headers):
    r = client.post("/api/inventory/products/999/audit", params={"current_temp": 3}, headers=manager_headers)
    assert r.status_code == 404


def test_staff_cannot_register_product(client, staff_headers):
    r = client.post("/api/inventory/products", json=PRODUCT, headers=staff_headers)
    assert r.status_code == 403


def test_request_without_token_rejected(client):
    r = client.post("/api/inventory/products", json=PRODUCT)
    assert r.status_code in (401, 403)
