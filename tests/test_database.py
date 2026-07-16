import os
import json
import pytest
from datetime import date
from app.database import HolidayDatabase

def test_database_load_and_queries(tmp_path):
    holidays_dir = tmp_path / "holidays"
    holidays_dir.mkdir()
    
    # 1. Valid 2026 JSON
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
            },
            {
                "date": "2026-05-01",
                "name": "Fiesta del Trabajo",
                "scope": "national"
            }
        ]
    }
    
    with open(holidays_dir / "2026.json", "w", encoding="utf-8") as f:
        json.dump(data_2026, f)

    # 2. Corrupt JSON
    with open(holidays_dir / "invalid.json", "w", encoding="utf-8") as f:
        f.write("{invalid-json")

    # 3. Missing fields in holiday entry
    data_missing = {
        "year": 2027,
        "holidays": [
            {
                "date": "2027-01-01"
            }
        ]
    }
    with open(holidays_dir / "missing.json", "w", encoding="utf-8") as f:
        json.dump(data_missing, f)

    # Initialize DB with mock path
    db = HolidayDatabase(str(tmp_path))

    # Assertions
    assert db.is_year_loaded(2026) is True
    
    year_holidays = db.get_year_holidays(2026)
    assert len(year_holidays) == 3
    # Check ordering
    assert year_holidays[0]["date"] == "2026-01-01"
    assert year_holidays[1]["date"] == "2026-05-01"
    assert year_holidays[2]["date"] == "2026-11-09"

    # Check day of week calculation
    assert year_holidays[0]["dayOfWeek"] == "THURSDAY"
    assert year_holidays[2]["dayOfWeek"] == "MONDAY"

    # Test get_holiday_for_date
    h = db.get_holiday_for_date(date(2026, 11, 9))
    assert h is not None
    assert h["name"] == "Nuestra Señora de la Soledad"

    h_non = db.get_holiday_for_date(date(2026, 11, 10))
    assert h_non is None

    # Test get_next_holiday
    next_h = db.get_next_holiday(date(2026, 4, 30))
    assert next_h is not None
    assert next_h["date"] == "2026-05-01"
    assert next_h["daysUntil"] == 1

    next_h_same = db.get_next_holiday(date(2026, 5, 1))
    assert next_h_same is not None
    assert next_h_same["date"] == "2026-05-01"
    assert next_h_same["daysUntil"] == 0

    next_h_none = db.get_next_holiday(date(2026, 11, 10))
    assert next_h_none is None
