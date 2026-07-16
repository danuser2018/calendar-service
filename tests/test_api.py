import pytest
from fastapi.testclient import TestClient
import app.main as app_main
from app.main import app, db as prod_db
from app.database import HolidayDatabase

@pytest.fixture(autouse=True)
def mock_db(tmp_path):
    holidays_dir = tmp_path / "holidays"
    holidays_dir.mkdir()
    
    # 2026 data
    data_2026 = {
        "version": 1,
        "year": 2026,
        "country": "ES",
        "region": "Madrid",
        "municipality": "Parla",
        "source": "https://example.com",
        "holidays": [
            {
                "date": "2026-01-01",
                "name": "Año Nuevo",
                "scope": "national"
            },
            {
                "date": "2026-11-09",
                "name": "Nuestra Señora de la Soledad",
                "scope": "local"
            }
        ]
    }
    with open(holidays_dir / "2026.json", "w", encoding="utf-8") as f:
        import json
        json.dump(data_2026, f)
        
    test_db = HolidayDatabase(str(tmp_path))
    # Replace the database in main
    app_main.db = test_db
    yield test_db
    # Restore
    app_main.db = prod_db

client = TestClient(app)

def test_health_endpoint():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_get_holidays_by_year_success():
    response = client.get("/api/v1/holidays?year=2026")
    assert response.status_code == 200
    data = response.json()
    assert data["year"] == 2026
    assert len(data["holidays"]) == 2
    assert data["holidays"][0]["date"] == "2026-01-01"
    assert data["holidays"][0]["dayOfWeek"] == "THURSDAY"

def test_get_holidays_by_year_not_found():
    response = client.get("/api/v1/holidays?year=2025")
    assert response.status_code == 404
    data = response.json()
    assert data["error"] == "DATA_NOT_FOUND"
    assert "No holiday data found for year 2025" in data["message"]
    assert data["status"] == 404

def test_get_holidays_by_date_is_holiday():
    response = client.get("/api/v1/holidays?date=2026-11-09")
    assert response.status_code == 200
    data = response.json()
    assert data["isHoliday"] is True
    assert data["holiday"]["name"] == "Nuestra Señora de la Soledad"
    assert data["holiday"]["dayOfWeek"] == "MONDAY"

def test_get_holidays_by_date_not_holiday():
    response = client.get("/api/v1/holidays?date=2026-11-10")
    assert response.status_code == 200
    data = response.json()
    assert data["isHoliday"] is False
    assert "holiday" not in data

def test_get_holidays_by_date_not_found():
    response = client.get("/api/v1/holidays?date=2025-01-01")
    assert response.status_code == 404
    data = response.json()
    assert data["error"] == "DATA_NOT_FOUND"

def test_get_holidays_invalid_parameters():
    # Both parameters
    response = client.get("/api/v1/holidays?year=2026&date=2026-11-09")
    assert response.status_code == 400
    assert response.json()["error"] == "INVALID_PARAMETERS"

    # Neither parameters
    response = client.get("/api/v1/holidays")
    assert response.status_code == 400
    assert response.json()["error"] == "INVALID_PARAMETERS"

def test_get_holidays_invalid_date_format():
    response = client.get("/api/v1/holidays?date=not-a-date")
    assert response.status_code == 400
    data = response.json()
    assert data["error"] == "INVALID_DATE_FORMAT"
    assert data["message"] == "Date format must be YYYY-MM-DD"

def test_get_next_holiday_success():
    response = client.get("/api/v1/holidays/next?from=2026-07-15")
    assert response.status_code == 200
    data = response.json()
    assert data["date"] == "2026-11-09"
    assert data["dayOfWeek"] == "MONDAY"
    assert data["name"] == "Nuestra Señora de la Soledad"
    assert data["daysUntil"] == 117

def test_get_next_holiday_not_found():
    response = client.get("/api/v1/holidays/next?from=2026-11-10")
    assert response.status_code == 404
    data = response.json()
    assert data["error"] == "NO_NEXT_HOLIDAY_FOUND"
    assert "No next holiday found from date 2026-11-10" in data["message"]

def test_get_next_holiday_invalid_date_format():
    response = client.get("/api/v1/holidays/next?from=not-a-date")
    assert response.status_code == 400
    assert response.json()["error"] == "INVALID_DATE_FORMAT"

def test_get_holidays_empty_database(tmp_path):
    empty_dir = tmp_path / "empty_holidays"
    empty_dir.mkdir()
    test_db = HolidayDatabase(str(empty_dir))
    
    original_db = app_main.db
    app_main.db = test_db
    try:
        response = client.get("/api/v1/holidays?year=2026")
        assert response.status_code == 404
        data = response.json()
        assert data["error"] == "DATA_NOT_FOUND"
        assert "No holiday data found for year 2026" in data["message"]
    finally:
        app_main.db = original_db

