import os
import chromadb
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
EMBED_MODEL = "text-embedding-3-small"
CHROMA_DIR = os.getenv("CHROMA_PERSIST_DIR", "./data/chroma")

_client = None
_openai_client = None

def get_chroma_client():
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(path = CHROMA_DIR)
    return _client

def get_openai_client():
    global _openai_client
    if _openai_client is None:
        _openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        print(_openai_client)
    return _openai_client
    
def get_collection(name: str):
    client = get_chroma_client()
    return client.get_or_create_collection(name)

def embed_texts(texts: list[str])->list[list[float]]:
    client = get_openai_client()
    print(client)
    resp = client.embeddings.create(model=EMBED_MODEL, input=texts)
    return [d.embedding for d in resp.data]

#querying
def query_vendor_performance(query_text:str, vendor_id: int | None = None, n_results: int = 5):
    collection = get_collection("vendor_performance")
    embedding = embed_texts([query_text])[0]
    where = {"vendor_id": vendor_id} if vendor_id is not None else None
    results = collection.query(
        query_embeddings=[embedding],
        n_results=n_results,
        where=where
    )
    return _flatten(results)

def query_vendor_profiles(query_text: str, trade: str | None = None, n_results: int = 3):
    collection = get_collection("vendor_profiles")
    embedding = embed_texts([query_text])[0]
    where={"trade":trade} if trade else None
    results = collection.query(
        query_embeddings=[embedding],
        n_results=n_results,
        where=where
    )
    return _flatten(results)

def query_property_context(query_text: str, property_id: int | None = None, n_results: int = 3):
    collection = get_collection("property_context")
    embedding = embed_texts([query_text])[0]
    where = {"property_id": property_id} if property_id is not None else None
    results = collection.query(query_embeddings=[embedding], n_results=n_results, where=where)
    return _flatten(results)

def _flatten(chroma_results)->list[dict]:
    docs = chroma_results.get("documents", [[]])[0]
    metas = chroma_results.get("metadatas", [[]])[0]
    return [{"document":d, "metadata":m} for d, m in zip(docs, metas)]

if __name__ == "__main__":
    # Quick manual test: python -m app.rag.pipeline
    from database.db import session_scope
    from app.rag.ingest import ingest_all
    with session_scope() as db:
        ingest_all(db)
    print(query_property_context("water heater leak"))