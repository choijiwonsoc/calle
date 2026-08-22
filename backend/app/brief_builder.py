from app.rag.rag_pipeline import query_property_context, query_vendor_performance

def build_market_rate_context(request)->str:
    hits = query_vendor_performance(request.issue_description, vendor_id=None, n_results=5)
    if not hits: return ""
    prices = [h["metadata"]["price"] for h in hits if h["metadata"].get("price") is not None]
    examples = "; ".join(h["document"] for h in hits[:3])
    price_range = f"${min(prices):.0f}-${max(prices):.0f}"
    return (
        f" For context, similar jobs across other vendors have historically "
        f"run {price_range}. Examples: {examples}. You can reference this "
        f"range if a quote seems unusually high, but don't be pushy about it."
    )
def build_quote_call_task(request, vendor)->str:
    property_hits = query_property_context(request.issue_description, property_id = request.property_id, n_results = 2)
    property_facts = " ".join(h["document"] for h in property_hits)
    vendor_hits = query_vendor_performance(
        request.issue_description, vendor_id=vendor.id, n_results=3
    )
    vendor_history = "; ".join(h["document"] for h in vendor_hits)
    history_line = (
        f" We've worked with {vendor.name} before: {vendor_history}."
        if vendor_hits else ""
    )
    market_context = build_market_rate_context(request)
    task = (
        f"Call {vendor.phone_number}. You are calling {vendor.name}, a {vendor.trade} "
        f"contractor, on behalf of a property management company to get a repair quote. "
        f"The issue: {request.issue_description}. "
        f"Property context: {property_facts}. "
        f"Urgency: {request.urgency}."
        f"{history_line}"
        f"{market_context} "
        f"Politely describe the issue, ask for a price quote and their earliest "
        f"availability, and ask if there's a minimum call-out fee or anything else "
        f"that would affect the price. If they ask clarifying questions, answer using "
        f"the property context above. Do not commit to a booking on this call -- "
        f"just gather the quote."
    )
    return task


QUOTE_RESULT_SCHEMA = {
    "type": "object",
    "required": ["quoted_price", "availability", "notes"],
    "properties": {
        "quoted_price": {"type": "number", "description": "Quoted price in USD"},
        "availability": {"type": "string", "description": "Earliest availability, in the vendor's own words"},
        "notes": {"type": "string", "description": "Any caveats, fees, or relevant details mentioned"},
        "confidence": {"type": "string", "enum": ["high", "medium", "low"]},
    },
    "additionalProperties": False,
}

def build_confirmation_call_task(request, vendor, quote, chosen_time_hint: str | None = None) -> str:
    time_ask=(
        f"Confirm the appointment for {chosen_time_hint}."
        if chosen_time_hint else "Confirm next appointment slot")
    task=(
        f"Call {vendor.phone_number}. You are calling {vendor.name} back to confirm "
        f"and book the repair job you got a quote for earlier. "
        f"The issue: {request.issue_description}. "
        f"The quoted price was ${quote.quoted_price:.0f} with availability: "
        f"{quote.availability_window}. {time_ask} "
        f"Get a clear confirmed date/time and ask what the property contact needs to "
        f"do to prepare for the visit (access instructions, who should be present)."
    )
    return task

CONFIRMATION_RESULT_SCHEMA={
    "type": "object",
    "required": ["confirmed", "confirmed_time"],
    "properties": {
        "confirmed": {"type": "boolean"},
        "confirmed_time":{"type": "string"},
        "prep_notes": {"type": "string", "description": "What the property needs to do to prepare"},
    },
    "additional_properties": False
}
    