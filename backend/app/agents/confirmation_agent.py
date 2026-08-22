from app.brief_builder import build_confirmation_call_task, CONFIRMATION_RESULT_SCHEMA
from app.calle_client import run_call, CalleCallError
from database.db import session_scope
from database.models import Booking

def confirm_booking(request, vendor, quote) -> int | None:
    task = build_confirmation_call_task(request, vendor, quote)
    try:
        call = run_call(task=task, result_schema=CONFIRMATION_RESULT_SCHEMA)
    except CalleCallError as e:
        print(f"Confirmation call failed: {e}")
        return None
    if call.get("status") != "completed" or not call.get("task_completed"):
        return None
    result = call.get("structured_result") or {}
    if not result.get("confirmed"):
        return None
    with session_scope() as db:
        booking = Booking(
            request_id=request.id,
            vendor_id=vendor.id,
            confirmed_time = result.get("confirmed_time"),
            confirmation_notes = result.get("prep_notes")
        )
        db.add(booking)
        db.flush()
        return booking.id