import os
import json
import logging
from datetime import date
from typing import Dict, List, Optional, Any

logger = logging.getLogger(__name__)

DAYS_OF_WEEK = {
    0: "MONDAY",
    1: "TUESDAY",
    2: "WEDNESDAY",
    3: "THURSDAY",
    4: "FRIDAY",
    5: "SATURDAY",
    6: "SUNDAY"
}

class HolidayDatabase:
    def __init__(self, data_dir: str):
        self.data_dir = data_dir
        # Map of year (int) -> Dict containing metadata and map of holidays
        # {2026: {"metadata": ..., "holidays": {date: holiday_entry_dict}}}
        self.years_data: Dict[int, Dict[str, Any]] = {}
        # Flat list of (holiday_date, holiday_entry_dict) across all years
        self.all_holidays: List[tuple[date, Dict[str, Any]]] = []
        self.load_data()

    def load_data(self):
        holidays_dir = os.path.join(self.data_dir, "holidays")
        if not os.path.exists(holidays_dir):
            logger.warning(f"Holidays directory does not exist: {holidays_dir}")
            return

        try:
            files = os.listdir(holidays_dir)
        except Exception as e:
            logger.warning(f"Failed to list holidays directory {holidays_dir}: {e}")
            return

        for filename in files:
            if not filename.endswith(".json"):
                continue
            filepath = os.path.join(holidays_dir, filename)
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    data = json.load(f)
                
                year = data.get("year")
                holidays_list = data.get("holidays")
                if not isinstance(year, int) or not isinstance(holidays_list, list):
                    logger.warning(f"Invalid structure in holiday file: {filepath}")
                    continue

                year_holidays = {}
                for h in holidays_list:
                    h_date_str = h.get("date")
                    h_name = h.get("name")
                    h_scope = h.get("scope")
                    if not h_date_str or not h_name or not h_scope:
                        logger.warning(f"Invalid holiday entry in {filepath}: {h}")
                        continue
                    
                    try:
                        h_date = date.fromisoformat(h_date_str)
                    except ValueError:
                        logger.warning(f"Invalid date format '{h_date_str}' in {filepath}")
                        continue
                    
                    day_of_week = DAYS_OF_WEEK[h_date.weekday()]
                    
                    holiday_entry = {
                        "date": h_date_str,
                        "dayOfWeek": day_of_week,
                        "name": h_name,
                        "scope": h_scope
                    }
                    year_holidays[h_date] = holiday_entry
                    self.all_holidays.append((h_date, holiday_entry))

                self.years_data[year] = {
                    "metadata": {
                        "version": data.get("version"),
                        "country": data.get("country"),
                        "region": data.get("region"),
                        "municipality": data.get("municipality"),
                        "source": data.get("source")
                    },
                    "holidays": year_holidays
                }
                logger.info(f"Loaded {len(year_holidays)} holidays for year {year} from {filename}")

            except (json.JSONDecodeError, FileNotFoundError) as e:
                logger.warning(f"Error loading holiday file {filepath}: {e}")
            except Exception as e:
                logger.warning(f"Unexpected error loading holiday file {filepath}: {e}")

        # Sort all holidays chronologically by date
        self.all_holidays.sort(key=lambda x: x[0])

    def get_year_holidays(self, year: int) -> Optional[List[Dict[str, Any]]]:
        if year not in self.years_data:
            return None
        # Return sorted by date
        sorted_keys = sorted(self.years_data[year]["holidays"].keys())
        return [self.years_data[year]["holidays"][k] for k in sorted_keys]

    def is_year_loaded(self, year: int) -> bool:
        return year in self.years_data

    def get_holiday_for_date(self, query_date: date) -> Optional[Dict[str, Any]]:
        year = query_date.year
        if year not in self.years_data:
            return None
        return self.years_data[year]["holidays"].get(query_date)

    def get_next_holiday(self, from_date: date) -> Optional[Dict[str, Any]]:
        for h_date, holiday_entry in self.all_holidays:
            if h_date >= from_date:
                days_until = (h_date - from_date).days
                result = dict(holiday_entry)
                result["daysUntil"] = days_until
                return result
        return None
