from pydantic import BaseModel, EmailStr
from datetime import date, time


class BookingRequest(BaseModel):
    message: str


class BookingResponse(BaseModel):
    name: str
    email: EmailStr
    interview_date: date
    interview_time: time
    status: str