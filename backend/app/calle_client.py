import os
from calle import CalleClient
from dotenv import load_dotenv
import time
import random
import hashlib

load_dotenv()

MOCK_MODE = os.getenv("CALLE_MOCK", "false").strip().lower() in ("1", "true", "yes")
MOCK_DELAY_S = float(os.getenv("CALLE_MOCK_DELAY_S", "2"))

class CalleCallError(Exception):
    pass

_client = None
def get_client()->CalleClient:
    global _client
    if _client is None:
        api_key = os.getenv("CALLE_API_KEY")
        if not api_key:
            raise CalleCallError(
                "CALLE_API_KEY is not set. Add it to your .env file. "
                "See the CALL-E installation guide to get a key from your dashboard."
            )
        _client = CalleClient(api_key=api_key)
    return _client

def run_call(task: str, result_schema: dict) -> dict:
    if MOCK_MODE:
        return _mock_run_call(task, result_schema)
    client = get_client()
    try: 
        call = client.calls.create_and_wait(
            task=task, result_schema=result_schema
        )
    except Exception as e:
        raise CalleCallError(f"CALL-E call failed: {e}") from e
    return call

def _mock_run_call(task: str, result_schema: dict)-> dict:
    time.sleep(MOCK_DELAY_S)
    return{
        "status": "completed",
        "task_completed": True,
        "structured_result": _generate_mock_result(task, result_schema),
        "evidence": f"[MOCK] No real call was placed. Task was: {task[:120]}...",
    }
def _generate_mock_result(task: str, result_schema: dict)-> dict:
    rng = _seeded_random(task)
    properties = result_schema.get("properties", {})
    result = {}
    for name, spec in properties.items():
        lname= name.lower()
        if "enum" in spec:
            result[name] = rng.choice(spec["enum"])
        elif spec.get("type") in ("number", "integer"):
            if "price" in lname:
                result[name] = round(rng.uniform(120, 650), 2)
            else:
                result[name] = round(rng.uniform(0, 100), 2)
        elif spec.get("type") == "boolean":
            result[name] = True
        elif spec.get("type") == "string":
            if "time" in lname or "availability" in lname:
                result[name] = rng.choice([
                    "today between 2-4pm",
                    "tomorrow morning",
                    "within 3 business days",
                    "next Monday",
                ])
            elif "note" in lname:
                result[name] = "[MOCK] Simulated response for local testing -- no real call was placed."
            else:
                result[name] = "mock value"
        else:
            result[name] = None
    return result

def _seeded_random(task: str)-> random.Random:
    seed = int(hashlib.sha256(task.encode()).hexdigest(), 16) % (2**32)
    return random.Random(seed)



