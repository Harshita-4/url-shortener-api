from sqlalchemy import Column, Integer, String, Text, TIMESTAMP
from sqlalchemy.sql import func
from app.database import Base


class URL(Base):
    # this table stores all the shortened URLs
    __tablename__ = "urls"

    id = Column(Integer, primary_key=True, index=True)
    original_url = Column(Text, nullable=False)
    short_code = Column(String(10), unique=True, nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now())
    click_count = Column(Integer, default=0)


class Click(Base):
    # this table logs every single click
    __tablename__ = "clicks"

    id = Column(Integer, primary_key=True, index=True)
    short_code = Column(String(10), nullable=False)
    clicked_at = Column(TIMESTAMP, server_default=func.now())


class Analytics(Base):
    # this table stores hourly aggregated stats
    __tablename__ = "analytics"

    id = Column(Integer, primary_key=True, index=True)
    short_code = Column(String(10), nullable=False)
    hour = Column(TIMESTAMP, nullable=False)
    total_clicks = Column(Integer, default=0)