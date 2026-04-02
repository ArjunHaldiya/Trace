import pytest
from rest_framework.test import APIClient
from events.models import Vehicle, VehicleEvent
from datetime import datetime, timezone


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def vehicle(db):
    return Vehicle.objects.create(
        vin="TEST0000000000001",
        model="Model 3",
        year=2023,
        owner_name="Test User"
    )


@pytest.fixture
def events(vehicle, db):
    VehicleEvent.objects.create(
        vehicle=vehicle, event_type="normal", speed=60,
        latitude=37.44, longitude=-122.14,
        severity="normal", timestamp=datetime(2024, 1, 1, 10, 0, tzinfo=timezone.utc)
    )
    VehicleEvent.objects.create(
        vehicle=vehicle, event_type="collision_warning", speed=30,
        latitude=37.44, longitude=-122.14,
        severity="critical", timestamp=datetime(2024, 1, 1, 11, 0, tzinfo=timezone.utc)
    )
    return VehicleEvent.objects.filter(vehicle=vehicle)


def test_vehicle_list_returns_200(api_client, vehicle, db):
    response = api_client.get("/api/vehicles/")
    assert response.status_code == 200


def test_vehicle_list_contains_vehicle(api_client, vehicle, db):
    response = api_client.get("/api/vehicles/")
    data = response.json()
    results = data if isinstance(data, list) else data.get("results", [])
    assert any(v["vin"] == "TEST0000000000001" for v in results)


def test_events_endpoint_returns_200(api_client, vehicle, events):
    response = api_client.get(f"/api/vehicles/{vehicle.id}/events/")
    assert response.status_code == 200


def test_anomalies_returns_only_critical(api_client, vehicle, events):
    response = api_client.get(f"/api/vehicles/{vehicle.id}/anomalies/")
    data = response.json()
    assert all(e["severity"] == "critical" for e in data)


def test_summary_counts_are_accurate(api_client, vehicle, events):
    response = api_client.get(f"/api/vehicles/{vehicle.id}/summary/")
    data = response.json()
    assert data["total_events"] == 2
    assert data["anomaly_count"] == 1


def test_csv_export_returns_correct_content_type(api_client, vehicle, events):
    response = api_client.get(f"/api/vehicles/{vehicle.id}/export/")
    assert response.status_code == 200
    assert "text/csv" in response["Content-Type"]