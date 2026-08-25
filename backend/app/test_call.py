from app.calle_client import run_call, CalleCallError
from app.brief_builder import QUOTE_RESULT_SCHEMA

import argparse
import json
import sys

DEFAULT_TEMPLATE = (
    "Call {phone}. You are calling to get a price quote for a small plumbing repair for a leaky kitchen faucet. Ask for a price estimate and earliest availability. Keep the call brief and only ask necessary questions."
)

def main():
    parser = argparse.ArgumentParser(description="Place one test Call-E call")
    parser.add_argument("phone", help="E.164 phone number to call, e.g. +15551234567")
    parser.add_argument("--task", default=None, help="Custom task test. Use {phone} as a placeholder for automatic substitution. Defaults to a generic quote-style task.")
    args = parser.parse_args()
    task = (args.task or DEFAULT_TEMPLATE).format(phone = args.phone)
    try:
        result = run_call(task=task, result_schema=QUOTE_RESULT_SCHEMA)
    except CalleCallError as e:
        print(f"Call failed: {e}", file=sys.stderr)
        sys.exit(1)
    print(json.dumps(result, indent=2, default=str))

if __name__ == "__main__":
    main()
