import os
from openai import OpenAI
from dotenv import load_dotenv

from database.models import VendorJob
from app.rag.rag_pipeline import query_vendor_performance

load_dotenv()
PRICE_WEIGHT = 0.5
RELIABILITY_WEIGHT = 0.4
AVAILABILITY_WEIGHT = 0.1

def _reliability_score(db_session, vendor_id:int)->float:
    jobs = db_session.query(VendorJob).filter(VendorJob.vendor_id == vendor_id).all()
    if not jobs:
        return 0.5
    on_time_rate = sum(1 for j in jobs if j.on_time)/len(jobs)
    ratings = [j.quality_rating for j in jobs if j.quality_rating is not None]
    avg_rating = (sum(ratings)/len(ratings)/5.0) if ratings else 0.5
    return 0.5* on_time_rate + 0.5*avg_rating

def _price_score(price: float, all_prices: list[float]) -> float:
    """Lower price = higher score, normalized against the other quotes in this batch."""
    if not all_prices or price is None:
        return 0.0
    lo, hi = min(all_prices), max(all_prices)
    if hi == lo:
        return 1.0
    return 1.0 - ((price - lo) / (hi - lo))
 
 
def _availability_score(availability_text: str | None) -> float:
    """Very simple heuristic: mentions of 'today'/'tomorrow' score higher than 'next week'."""
    if not availability_text:
        return 0.3
    text = availability_text.lower()
    if "today" in text or "tomorrow" in text or "same day" in text:
        return 1.0
    if "week" in text:
        return 0.4
    return 0.6


def score_quotes(db_session, quotes: list) -> list[dict]:
    """
    quotes: list of Quote ORM objects (only ones with call_status == 'completed'
    should be passed in).
    Returns a list of {quote, vendor, score, breakdown} sorted best-first.
    """
    completed = [q for q in quotes if q.call_status == "completed" and q.quoted_price is not None]
    if not completed:
        return []
 
    all_prices = [q.quoted_price for q in completed]
    scored = []
    for q in completed:
        price_s = _price_score(q.quoted_price, all_prices)
        reliability_s = _reliability_score(db_session, q.vendor_id)
        availability_s = _availability_score(q.availability_window)
        total = (
            PRICE_WEIGHT * price_s
            + RELIABILITY_WEIGHT * reliability_s
            + AVAILABILITY_WEIGHT * availability_s
        )
        scored.append({
            "quote": q,
            "vendor_id": q.vendor_id,
            "score": round(total, 3),
            "breakdown": {
                "price_score": round(price_s, 3),
                "reliability_score": round(reliability_s, 3),
                "availability_score": round(availability_s, 3),
            },
        })
    print(scored)
    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored

def explain_winner(db_session, winner: dict, all_scored: list[dict], vendor_name_lookup: dict) -> str:
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    winner_vendor = vendor_name_lookup[winner["vendor_id"]]
    history_hits = query_vendor_performance("reliability_history", vendor_id=winner["vendor_id"], n_results=3)
    history_text = "\n".join(h["document"] for h in history_hits) or "No prior job history."
    others_summary = "\n".join(
        f"- {vendor_name_lookup[s['vendor_id']]}: ${s['quote'].quoted_price:.0f}, score {s['score']}"
        for s in all_scored if s is not winner
    )
    prompt = (
        f"Explain in 2-3 sentences why {winner_vendor} was chosen as the best vendor "
        f"quote, for a property manager reading a dashboard. "
        f"Winning quote: ${winner['quote'].quoted_price:.0f}, availability: "
        f"{winner['quote'].availability_window}, score breakdown: {winner['breakdown']}.\n"
        f"Their relevant job history:\n{history_text}\n\n"
        f"Other options considered:\n{others_summary or 'None'}\n\n"
        f"Be specific and concrete, not generic."
    )
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_tokens=200,
    )
    return resp.choices[0].message.content.strip()