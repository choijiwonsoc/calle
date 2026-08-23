from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, JSON
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class Vendor(Base):
    __tablename__ = "vendors"
    id = Column(Integer, primary_key = True)
    name = Column(String, nullable = False)
    trade = Column(String, nullable = False)
    phone_number = Column(String, nullable = False)
    service_area = Column(String, nullable = True)
    profile = Column(Text, nullable = True)
    jobs = relationship("VendorJob", back_populates="vendor")
    quotes = relationship("Quote", back_populates="vendor")

class VendorJob(Base):
    __tablename__ = "vendor_jobs"
    id = Column(Integer, primary_key = True)
    vendor_id = Column(Integer, ForeignKey("vendors.id"), nullable = False)
    summary = Column(Text, nullable = False)
    price = Column(Float, nullable = False)
    on_time = Column(Boolean, default = True)
    quality_rating = Column(Float, nullable = True)
    response_time = Column(Float, nullable = True)
    job_date = Column(DateTime, default = datetime.utcnow)
    vendor = relationship("Vendor", back_populates="jobs")

class Quote(Base):
    __tablename__ = "quotes"
    id = Column(Integer, primary_key = True)
    request_id = Column(Integer, ForeignKey("maintenance_requests.id"), nullable = False)
    vendor_id = Column(Integer, ForeignKey("vendors.id"), nullable = False)
    quoted_price = Column(Float, nullable = True)
    availability_window = Column(String, nullable = True)
    notes = Column(Text, nullable = True)
    confidence = Column(Float, nullable = True)
    call_transcript = Column(Text, nullable = True)
    call_status = Column(String, default = "pending")
    created_at = Column(DateTime, default = datetime.utcnow)
    request = relationship("MaintenanceRequest", back_populates="quotes")
    vendor = relationship("Vendor", back_populates="quotes")

class MaintenanceRequest(Base):
    __tablename__ = "maintenance_requests"
    id = Column(Integer, primary_key = True)
    property_id = Column(Integer, ForeignKey("properties.id"), nullable = False)
    issue_description=Column(Text, nullable = False)
    trade_needed = Column(String, nullable = False)
    urgency = Column(String, default="normal")
    status = Column(String, default="pending")
    created_at = Column(DateTime, default=datetime.utcnow)
    property = relationship("Property", back_populates="requests")
    quotes = relationship("Quote", back_populates="request")
    booking = relationship("Booking", back_populates="request")
    workflow_result = Column(JSON, nullable=True)

class Property(Base):
    __tablename__ = "properties"
    id = Column(Integer, primary_key = True)
    address = Column(String, nullable = False)
    unit_details = Column(Text, nullable = True)
    requests = relationship("MaintenanceRequest", back_populates="property")

class Booking(Base):
    __tablename__ = "bookings"
    id = Column(Integer, primary_key = True)
    request_id = Column(Integer, ForeignKey("maintenance_requests.id"), nullable = False)
    vendor_id = Column(Integer, ForeignKey("vendors.id"), nullable = False)
    confirmed_time = Column(String, nullable = True)
    confirmation_notes = Column(Text, nullable = True)
    calendar_event_id = Column(String, nullable = True)
    created_at = Column(DateTime, default=datetime.utcnow)
    request = relationship("MaintenanceRequest", back_populates = "booking")