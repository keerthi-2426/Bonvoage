from sqlalchemy import Column, Integer, String, Text, Date, ForeignKey
from .database import Base


class Trip(Base):
    __tablename__ = "trips"

    id = Column(Integer, primary_key=True, index=True)

    destination = Column(String, nullable=False)

    start_date = Column(Date, nullable=True)

    end_date = Column(Date, nullable=True)

    travelers = Column(Integer, default=1)

    budget = Column(String, nullable=True)

    interests = Column(Text, nullable=True)


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)

    trip_id = Column(Integer, nullable=True)

    filename = Column(String, nullable=False)

    file_path = Column(String, nullable=False)