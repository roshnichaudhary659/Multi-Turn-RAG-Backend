from sqlalchemy import Column, Integer, String, Date, Time
from app.core.database import Base


class InterviewBooking(Base):
    __tablename__ = "interview_bookings"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, nullable=False)
    interview_date = Column(Date, nullable=False)
    interview_time = Column(Time, nullable=False)