from pydantic import BaseModel
from typing import Optional, List

class HealthResponse(BaseModel):
    status: str

class HolidayInfo(BaseModel):
    date: str
    dayOfWeek: str
    name: str
    scope: str

class HolidayDateResponse(BaseModel):
    isHoliday: bool
    holiday: Optional[HolidayInfo] = None

class HolidayYearResponse(BaseModel):
    year: int
    holidays: List[HolidayInfo]

class NextHolidayResponse(BaseModel):
    date: str
    dayOfWeek: str
    name: str
    scope: str
    daysUntil: int

class ErrorResponse(BaseModel):
    error: str
    message: str
    status: int
