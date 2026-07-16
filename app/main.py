import logging
from datetime import date as dt_date
from typing import Optional, Union
from fastapi import FastAPI, Query
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.config import settings
from app.database import HolidayDatabase
from app.models import (
    HealthResponse, HolidayInfo, HolidayDateResponse,
    HolidayYearResponse, NextHolidayResponse
)

# Setup logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Calendar Service",
    description="Offline microservice to query official holidays for Nova-2",
    version="1.0.0"
)

# Initialize database
db = HolidayDatabase(settings.DATA_DIR)

class CalendarException(Exception):
    def __init__(self, error_code: str, message: str, status_code: int):
        self.error_code = error_code
        self.message = message
        self.status_code = status_code

@app.exception_handler(CalendarException)
async def calendar_exception_handler(request, exc: CalendarException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.error_code,
            "message": exc.message,
            "status": exc.status_code
        }
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc: RequestValidationError):
    errors_summary = "; ".join([f"{'.'.join(str(p) for p in err['loc'])}: {err['msg']}" for err in exc.errors()])
    return JSONResponse(
        status_code=400,
        content={
            "error": "INVALID_PARAMETERS",
            "message": f"Validation error: {errors_summary}",
            "status": 400
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc: Exception):
    logger.exception("Unhandled error occurred")
    return JSONResponse(
        status_code=500,
        content={
            "error": "INTERNAL_ERROR",
            "message": "Internal server error.",
            "status": 500
        }
    )

@app.get("/api/v1/health", response_model=HealthResponse)
async def health():
    return HealthResponse(status="ok")

@app.get("/api/v1/holidays", response_model=Union[HolidayDateResponse, HolidayYearResponse], response_model_exclude_none=True)
async def get_holidays(
    date: Optional[str] = Query(None, description="Date in YYYY-MM-DD format"),
    year: Optional[int] = Query(None, description="Year to list all holidays")
):
    if date is not None and year is not None:
        raise CalendarException(
            error_code="INVALID_PARAMETERS",
            message="Provide either 'date' or 'year', not both",
            status_code=400
        )
    if date is None and year is None:
        raise CalendarException(
            error_code="INVALID_PARAMETERS",
            message="Either 'date' or 'year' parameter must be provided",
            status_code=400
        )
    
    if date is not None:
        try:
            parsed_date = dt_date.fromisoformat(date)
        except ValueError:
            raise CalendarException(
                error_code="INVALID_DATE_FORMAT",
                message="Date format must be YYYY-MM-DD",
                status_code=400
            )
        
        q_year = parsed_date.year
        if not db.is_year_loaded(q_year):
            raise CalendarException(
                error_code="DATA_NOT_FOUND",
                message=f"No holiday data found for year {q_year}",
                status_code=404
            )
        
        holiday = db.get_holiday_for_date(parsed_date)
        if holiday:
            return HolidayDateResponse(
                isHoliday=True,
                holiday=HolidayInfo(**holiday)
            )
        else:
            return HolidayDateResponse(isHoliday=False)

    if year is not None:
        if not db.is_year_loaded(year):
            raise CalendarException(
                error_code="DATA_NOT_FOUND",
                message=f"No holiday data found for year {year}",
                status_code=404
            )
        holidays = db.get_year_holidays(year)
        holiday_models = [HolidayInfo(**h) for h in holidays]
        return HolidayYearResponse(year=year, holidays=holiday_models)

@app.get("/api/v1/holidays/next", response_model=NextHolidayResponse)
async def get_next_holiday(
    from_date: str = Query(..., alias="from", description="Starting date in YYYY-MM-DD format")
):
    try:
        parsed_date = dt_date.fromisoformat(from_date)
    except ValueError:
        raise CalendarException(
            error_code="INVALID_DATE_FORMAT",
            message="Date format must be YYYY-MM-DD",
            status_code=400
        )
    
    next_h = db.get_next_holiday(parsed_date)
    if next_h:
        return NextHolidayResponse(**next_h)
    else:
        raise CalendarException(
            error_code="NO_NEXT_HOLIDAY_FOUND",
            message=f"No next holiday found from date {from_date}",
            status_code=404
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=False
    )
