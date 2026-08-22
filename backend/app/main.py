import threading 
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel, ConfigDict
from database.db import init_db, get_db
from fastapi.middleware.cors import CORSMiddleware
from database.models import MaintenanceRequest, Property, Quote, Vendor, Booking
from sqlalchemy.orm import Session
import threading
from contextlib import asynccontextmanager
from app.orchestrator import run_workflow

@asynccontextmanager
async def lifespan(app: FastAPI):
    print(" Starting...")
    init_db()
    yield
    print("Shutting down...")

app = FastAPI(lifespan=lifespan, title= "vendor quote negotiator")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class MaintenanceRequestIn(BaseModel):
    property_id: int
    issue_description: str
    trade_needed: str
    urgency: str = "normal"

class PropertyIn(BaseModel):
    address: str
    unit_details: str

class QuoteOut(BaseModel):
    id: int
    vendor_id: int
    quoted_price: float | None=None
    availability_window: str | None=None
    notes: str | None=None
    call_status: str
    model_config = ConfigDict(from_attributes=True)

class MaintenanceRequestOut(BaseModel):
    id: int
    property_id: int
    issue_description: str
    trade_needed: str
    urgency: str
    status: str
    quotes: list[QuoteOut] = []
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


# ACTUAL impt function
@app.post("/maintenance-requests/{request_id}/run")
def run_request(request_id: int, db: Session = Depends(get_db)):
    req = db.get(MaintenanceRequest, request_id)
    if req is None:
        raise HTTPException(404, f"No maintenance request for {request_id}")
    if req.status != "pending":
        raise HTTPException(400, f"Request is already {req.status}")
    thread = threading.Thread(target=run_workflow, args=(request_id,), daemon=True)
    thread.start()
    return {"id": request_id, "status": "quoting", "message": "Workflow started"}

@app.get("/properties/get")
def list_properties(db: Session = Depends(get_db)):
    return db.query(Property).all()

@app.post("/properties")
def create_property(payload: PropertyIn, db: Session = Depends(get_db)):
    req = Property(
        address= payload.address,
        unit_details = payload.unit_details,
    )
    db.add(req)
    db.commit()
    db.flush()
    return {"id": req.id, "status": req.status}


@app.get("/vendors")
def list_vendors(db: Session = Depends(get_db)):
    return db.query(Vendor).all()


@app.get(
    "/maintenance-requests/get",
    response_model=list[MaintenanceRequestOut]
)
def list_maintenance_requests(db: Session = Depends(get_db)):
    requests = db.query(MaintenanceRequest).all()

    result = []

    for req in requests:
        quotes = (
            db.query(Quote)
            .filter(Quote.request_id == req.id)
            .all()
        )

        booking = (
            db.query(Booking)
            .filter(Booking.request_id == req.id)
            .first()
        )

        result.append(
            MaintenanceRequestOut(
                id=req.id,
                property_id=req.property_id,
                issue_description=req.issue_description,
                trade_needed=req.trade_needed,
                urgency=req.urgency,
                status=req.status,
                quotes=quotes,
                booking_vendor_id=(
                    booking.vendor_id if booking else None
                ),
                booking_confirmed_time=(
                    booking.confirmed_time
                    if booking
                    else None
                ),
            )
        )
        print(result)

    return result

@app.get(
    "/maintenance-requests/{request_id}",
    response_model=MaintenanceRequestOut
)
def get_request(request_id: int, db: Session = Depends(get_db)):
    req = db.get(MaintenanceRequest, request_id)

    if req is None:
        raise HTTPException(
            404,
            f"No maintenance request with {request_id}"
        )

    quotes = (
        db.query(Quote)
        .filter(Quote.request_id == request_id)
        .all()
    )

    booking = (
        db.query(Booking)
        .filter(Booking.request_id == request_id)
        .first()
    )

    return MaintenanceRequestOut(
        id=req.id,
        property_id=req.property_id,
        issue_description=req.issue_description,
        trade_needed=req.trade_needed,
        urgency=req.urgency,
        status=req.status,
        quotes=quotes,
        booking_vendor_id=booking.vendor_id if booking else None,
        booking_confirmed_time=(
            booking.confirmed_time if booking else None
        ),
    )

