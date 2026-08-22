from database.models import Vendor, MaintenanceRequest, Quote
from app.rag.rag_pipeline import query_vendor_profiles
from database.db import session_scope
from concurrent.futures import ThreadPoolExecutor, as_completed
from app.agents.quote_agent import get_quote_from_vendor
from app.agents.comparison_agent import score_quotes, explain_winner
from app.agents.confirmation_agent import confirm_booking

MAX_CONCURRENT_CALLS = 3
VENDORS_TO_CALL=3

#semantic vendor selection
def select_vendors(db, request)-> list[Vendor]:
    hits = query_vendor_profiles(request.issue_description, trade=request.trade_needed, n_results=VENDORS_TO_CALL)
    vendor_ids = [h["metadata"]["vendor_id"] for h in hits]
    if not vendor_ids:
        return db.query(Vendor).filter(Vendor.trade == request.trade_needed).limit(VENDORS_TO_CALL).all()
    vendors = db.query(Vendor).filter(Vendor.id.in_(vendor_ids)).all()
    order = {vid: i for i, vid in enumerate(vendor_ids)}
    vendors.sort(key=lambda v: order.get(v.id, len(order)))
    return vendors

# key kEY KEYYYY !!
def run_workflow(requestId:int)-> dict:
    #part 1: search for vendors
    with session_scope() as db:
        request = db.get(MaintenanceRequest, requestId)
        if request is None:
            raise ValueError(f"No maintenance request with ${requestId}")
        vendors = select_vendors(db, request)
        for vendor in vendors:
            print(vendor.name)
        request.status = "quoting"
        vendor_ids = [v.id for v in vendors]
        vendor_objs = {v.id: v for v in vendors}
        request_snapshot = request
    if not vendor_ids:
        with session_scope() in db:
            req = db.get(MaintenanceRequest, requestId)
            req.status = "failed"
            return {"status": "failed", "reason": f"No vendors found for trade '{request_snapshot.trade_needed}'"}

    #part 2: concurrently contact and get quotes from vendors
    quote_ids = []
    with ThreadPoolExecutor(max_workers=MAX_CONCURRENT_CALLS) as pool:
        futures={
            pool.submit(get_quote_from_vendor, request_snapshot, vendor_objs[vid]):vid
            for vid in vendor_ids
        }
        for future in as_completed(futures):
            quote_ids.append(future.result())
    #part 3: compare quotes and choose a winner
    with session_scope() as db:
        request = db.get(MaintenanceRequest, requestId)
        request.status = "comparing"
        quotes = db.query(Quote).filter(Quote.id.in_(quote_ids)).all()
        scored = score_quotes(db, quotes)
        if not scored:
            request.status="failed"
            return {"status": "failed", "reason": "No vendor returned a usable quote"}
        winner = scored[0]
        vendor_name_lookup = {v.id: v.name for v in vendors}
        justification = explain_winner(db, winner,scored, vendor_name_lookup)
        winning_vendor_id = winner["vendor_id"]
        winning_quote_id = winner["quote"].id
        print(justification)

    #part 4: confirmation call & booking w winner
    with session_scope() as db:
        request = db.get(MaintenanceRequest, requestId)
        vendor = db.get(Vendor, winning_vendor_id)
        quote = db.get(Quote, winning_quote_id)
        vendor_detached = vendor
        quote_detached = quote
    booking_id = confirm_booking(request_snapshot, vendor_detached, quote_detached)
    with session_scope() as db:
        request = db.get(MaintenanceRequest, requestId)
        request.status = "booked" if booking_id else "failed"
    print("Booking has been successful: ", booking_id, vendor.name)
    return{
        "status": "booked" if booking_id else "failed",
        "winning_vendor_id": winning_vendor_id,
        "winning_quote_id": winning_quote_id,
        "justification": justification,
        "booking_id": booking_id,
        "all_scores":[
            {"vendor_id": s["vendor_id"], "score": s["score"], "breakdown": s["breakdown"]}
            for s in scored
        ],
    }




