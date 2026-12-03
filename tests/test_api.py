from fastapi.testclient import TestClient

from src.api.main import app

client = TestClient(app)


def test_home():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["project"] == "VeriQuery"


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_analytics_overview():
    response = client.get("/analytics/overview")

    assert response.status_code == 200

    data = response.json()

    assert data["delivered_orders"] > 0
    assert data["unique_customers"] > 0
    assert data["total_revenue_brl"] > 0
    assert data["average_order_value_brl"] > 0


def test_product_categories():
    response = client.get("/analytics/categories")

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)
    assert len(data) > 0
    assert "category" in data[0]
    assert "revenue_brl" in data[0]


def test_monthly_revenue():
    response = client.get("/analytics/monthly-revenue")

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)
    assert len(data) > 0
    assert "month" in data[0]
    assert "revenue_brl" in data[0]


def test_customer_segments():
    response = client.get("/analytics/customer-segments")

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)
    assert len(data) == 4
    assert "segment" in data[0]
    assert "total_customers" in data[0]


def test_segment_revenue():
    response = client.get("/analytics/segment-revenue")

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)
    assert len(data) == 4
    assert "segment" in data[0]
    assert "revenue_brl" in data[0]
