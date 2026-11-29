PRODUCT = {
    "sku": "MILK-001",
    "name": "Fresh Milk",
    "category": "Dairy",
    "quantity": 50,
    "max_temperature": 4.0,
    "expiry_date": "2026-12-31T00:00:00",
}


def shipment(tracking="TRK-001", temp=3.0, qty=20, product_id=1):
    return {
        "tracking_number": tracking,
        "product_id": product_id,
        "quantity": qty,
        "origin": "Dammam",
        "destination": "Riyadh",
        "arrival_temp": temp,
    }


def setup_product(client, headers):
    client.post("/api/inventory/products", json=PRODUCT, headers=headers)


def test_receive_safe_shipment(client, manager_headers):
    setup_product(client, manager_headers)
    r = client.post("/api/shipments", json=shipment(temp=3.0), headers=manager_headers)
    assert r.status_code == 201
    assert r.json()["status"] == "RECEIVED"


def test_hot_shipment_marked_damaged(client, manager_headers):
    setup_product(client, manager_headers)
    r = client.post("/api/shipments", json=shipment(temp=9.0), headers=manager_headers)
    assert r.status_code == 201
    assert r.json()["status"] == "DAMAGED"


def test_duplicate_tracking_number_rejected(client, manager_headers):
    setup_product(client, manager_headers)
    client.post("/api/shipments", json=shipment(), headers=manager_headers)
    r = client.post("/api/shipments", json=shipment(), headers=manager_headers)
    assert r.status_code == 400


def test_shipment_for_unknown_product(client, manager_headers):
    r = client.post("/api/shipments", json=shipment(product_id=999), headers=manager_headers)
    assert r.status_code == 404


def test_zero_quantity_rejected(client, manager_headers):
    setup_product(client, manager_headers)
    r = client.post("/api/shipments", json=shipment(qty=0), headers=manager_headers)
    assert r.status_code == 422


def test_staff_cannot_receive_shipment(client, manager_headers, staff_headers):
    setup_product(client, manager_headers)
    r = client.post("/api/shipments", json=shipment(), headers=staff_headers)
    assert r.status_code == 403


def test_damage_report_counts(client, manager_headers):
    setup_product(client, manager_headers)
    client.post("/api/shipments", json=shipment("TRK-001", temp=3.0), headers=manager_headers)
    client.post("/api/shipments", json=shipment("TRK-002", temp=9.0), headers=manager_headers)
    r = client.get("/api/shipments/damage-report", headers=manager_headers)
    assert r.status_code == 200
    body = r.json()
    assert body["total_shipments"] == 2
    assert body["damaged_count"] == 1
    assert body["damage_rate_percent"] == 50.0
