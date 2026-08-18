import threading 
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from database.db import init_db, get_db
from database.models import MaintenanceRequest, Property, Quote, Vendor, Booking
from sqlalchemy.orm import Session
import threading
from orchestrator import run_workflow

app = FastAPI(title="Vendor Quote Negotiation")

@app.on_event("startup")
def on_startup():
    init_db()

class MaintenanceRequestIn(BaseModel):
    property_id: int
    issue_description: str
    trade_needed: str
    urgency: str = "normal"

class QuoteOut(BaseModel):
    id: int
    vendor_id: int
    quoted_price: float
    availability_window: str
    notes: str | None
    call_status: str

    class Config:
        from_attributes = True

class RequestStatusOut(BaseModel):
    id: int
    status: str
    issue_description: str
    quotes = list[QuoteOut]
    booking_vendor_id: int | None = None
    booking_confirmed_time: str | None = None

 
#endpoints for frontend to call when needy
@app.post("/maintenance-requests")
def create_request(payload:MaintenanceRequestIn, db: Session = Depends(get_db)):
    prop = db.get(Property, payload.property_id)
    if prop is None:
        raise HTTPException(404, f"No property with ${payload.property_id}")
    req = MaintenanceRequest(
        property_id= payload.property_id,
        issue_description = payload.issue_description,
        trade_needed=payload.trade_needed,
        urgency=payload.urgency
    )
    db.add(req)
    db.commit()
    db.refresh(req)
    return {"id": req.id, "status": req.status}

@app.get("/maintenance-requests/{request_id}", response_model=RequestStatusOut)
def get_request(request_id: int, db: Session = Depends(get_db)):
    req = db.get(MaintenanceRequest, request_id)
    if req is None:
        raise HTTPException(404, f"No maintenance request with {request_id}")
    quotes = db.query(Quote).filter(Quote.request_id == request_id).all()
    booking = db.query(Booking).filter(Booking.request_id == request_id).all()
    return RequestStatusOut(
        id=req.id,
        status=req.status,
        issue_description=req.issueDescription,
        quotes=quotes,
        booking_vendor_id = booking.vendor_id if booking else None,
        booking_confirmed_time = booking.confirmed_time if booking else None
    )

# ACTUAL impt function
@app.post("/maintenance-requests/{request_id}/run")
def run_request(request_id: int, db: Session = Depends(get_db)):
    req = db.get(MaintenanceRequest, request_id)
    if req is None:
        raise HTTPException(404, f"No maintenance request for {request_id}")
    if req.status != "pending":
        raise HTTPException(400, f"Request is already {req.status}")
    thread = threading.Thread(target=run_workflow, args=(request_id), daemon=True)
    thread.start()
    return {"id": request_id, "status": "quoting", "message": "Workflow started"}

@app.get("/properties")
def list_properties(db: Session = Depends(get_db)):
    return db.query(Property).all()

@app.get("/vendors")
def list_vendors(db: Session = Depends(get_db)):
    return db.query(Vendor).all()