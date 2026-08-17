import os
from openai import OpenAI
from dotenv import load_dotenv

from database.models import VendorJob
from rag.rag_pipeline import query_vendor_performance

load_dotenv()
PRICE_WEIGHT = 0.5
RELIABILITY_WEIGHT = 0.4
AVAILABILITY_WEIGHT = 0.1

