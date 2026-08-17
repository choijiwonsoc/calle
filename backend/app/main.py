import threading 
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from database.db import init_db, get_db
from database.models import MaintenanceRequest, Property
from sqlalchemy.orm import Session

app = FastAPI(title="Vendor Quote Negotiation")

@app.on_event("startup")
def on_startup():
    init_db()

class MaintenanceRequestIn(BaseModel):
    property_id: int
    issue_description: str
    trade_needed: str
    urgency: str = "normal"

 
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
