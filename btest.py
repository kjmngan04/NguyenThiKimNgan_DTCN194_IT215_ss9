from fastapi import FastAPI, status, Request, HTTPException
from datetime import datetime
from pydantic import BaseModel
from typing import Optional, Any
from fastapi.responses import JSONResponse

app = FastAPI()

flights_db = [
    {"id": 1, "flight_number": "VN-213", "destination": "Da Nang", "available_seats": 45, "status": "scheduled", "created_at": "2026-07-01T06:00:00Z"},
    {"id": 2, "flight_number": "VJ-122", "destination": "Phu Quoc", "available_seats": 12, "status": "scheduled", "created_at": "2026-07-01T07:30:00Z"}
]

class BaseResponse(BaseModel):
    status_code: int
    message: str
    data: Optional[Any]
    error: Optional[str]
    timestamp: str
    path: str


class FlightCreate(BaseModel):
    flight_number: str
    destination: str
    available_seats: int


def create_response(
    request: Request,
    status_code: int,
    message: str,
    data=None,
    error=None
):
    return BaseResponse(
        status_code=status_code,
        message=message,
        data=data,
        error=error,
        timestamp=datetime.now().isoformat(),
        path=request.url.path
    )


@app.get("/flights")
def get_flights(request: Request, status: str = None):
    if status:
        result = []
        for f in flights_db:
            if f["status"] == status:
                result.append(f)
    else:
        result = flights_db

    return create_response(
        request,
        status.HTTP_200_OK,
        "Lấy danh sách chuyến bay thành công",
        result
    )


@app.post("/flights")
def create_flight(flight: FlightCreate, request: Request):

    for f in flights_db:
        if f["flight_number"] == flight.flight_number:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Chuyến bay đã tồn tại"
            )

    new_id = len(flights_db) + 1

    new_flight = {
        "id": new_id,
        "flight_number": flight.flight_number,
        "destination": flight.destination,
        "available_seats": flight.available_seats,
        "status": "scheduled",
        "created_at": datetime.now().isoformat()
    }

    flights_db.append(new_flight)

    return create_response(
        request,
        status.HTTP_201_CREATED,
        "Tạo chuyến bay thành công",
        new_flight
    )


@app.delete("/flights/{flight_id}")
def delete_flight(flight_id: int, request: Request):

    for f in flights_db:
        if f["id"] == flight_id:
            flights_db.remove(f)
            return create_response(
                request,
                status.HTTP_200_OK,
                "Xóa chuyến bay thành công",
                None
            )

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Không tìm thấy chuyến bay"
    )


@app.exception_handler(HTTPException)
def http_exception_handler(request: Request, exc: HTTPException):

    response = create_response(
        request=request,
        status_code=exc.status_code,
        message="Thất bại",
        data=None,
        error=exc.detail
    )

    return JSONResponse(
        status_code=exc.status_code,
        content=response.model_dump()
    )