from app.calle_client import run_call, CalleCallError
from database.models import Quote
from app.brief_builder import QUOTE_RESULT_SCHEMA, build_quote_call_task
from database.db import session_scope

def get_quote_from_vendor(request, vendor)->int:
    with session_scope() as db:
        quote = Quote(request_id = request.id, vendor_id = vendor.id, call_status = "pending")
        db.add(quote)
        db.flush()
        quote_id = quote.id
    task = build_quote_call_task(request, vendor)
    
    try:
        call = run_call(task = task, result_schema=QUOTE_RESULT_SCHEMA)
    except CalleCallError as e:
        with session_scope() as db:
            q = db.get(Quote, quote_id)
            q.call_status = "failed"
            q.notes = str(e)
        return quote_id
    with session_scope() as db:
        q = db.get(Quote, quote_id)
        if call.get("status") == "completed" and call.get("task_completed"):
            result = call.get("structured_result") or {}
            q.call_status = "completed"
            q.quoted_price = result.get("quoted_price")
            q.availability_window = result.get("availability_window")
            q.notes = result.get("notes")
            q.confidence = {"high": 1.0, "medium": 0.6, "low": 0.3}.get(result.get("confidence"), None)
            q.call_transcript = call.get("evidence")
        else:
            q.call_status = call.get("status", "failed")
            q.notes = f"task_completed={call.get('task_completed')}; evidence={call.get('evidence')}"
    return quote_id