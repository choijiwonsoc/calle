import os
from calle import CalleClient
from dotenv import load_dotenv

load_dotenv()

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
    client = get_client()
    try: 
        call = client.calls.create_and_wait(
            task=task, result_schema=result_schema
        )
    except Exception as e:
        raise CalleCallError(f"CALL-E call failed: {e}") from e
    return call

