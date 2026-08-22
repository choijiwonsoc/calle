from app.rag.rag_pipeline import embed_texts, get_collection

def ingest_vendor_jobs(db_session):
    from database.models import VendorJob, Vendor
    collection = get_collection("vendor_performance")
    jobs = db_session.query(VendorJob).all()
    if not jobs:
        print("No vendor jobs to ingest")
        return
    docs, ids, metadatas = [],[],[]
    for job in jobs:
        vendor = db_session.get(Vendor, job.vendor_id)
        text=(
            f"Vendor: {vendor.name} ({vendor.trade}). "
            f"Job: {job.summary}. Price: ${job.price:.0f}. "
            f"On time: {'yes' if job.on_time else 'no'}. "
            f"Quality rating: {job.quality_rating}/5. "
        )
        docs.append(text)
        ids.append(f"job-{job.id}")
        metadatas.append({
            "vendor_id": vendor.id,
            "vendor_name": vendor.name,
            "trade": vendor.trade,
            "price": job.price,
            "on_time": job.on_time,
            "quality_rating": job.quality_rating or 0.0,
        })
    embeddings = embed_texts(docs)
    collection.upsert(ids = ids, documents = docs, embeddings = embeddings, metadatas=metadatas)
    print(f"Ingested {len(docs)} vendor job docs into 'vendor_performance'.")

def ingest_vendor_profiles(db_session):
    from database.models import Vendor
    collection = get_collection("vendor_profiles")
    vendors = db_session.query(Vendor).all()
    if not vendors:
        print("No vendors to ingest")
        return
    docs, ids, metadatas = [],[],[]
    for vendor in vendors:
        text = f"{vendor.name} ({vendor.trade}, {vendor.service_area}). {vendor.profile}"
        docs.append(text)
        ids.append(f"vendor-{vendor.id}")
        metadatas.append({"vendor_id": vendor.id, "trade": vendor.trade, "vendor_name": vendor.name})
    embeddings = embed_texts(docs)
    collection.upsert(ids = ids, documents = docs, embeddings=embeddings, metadatas=metadatas)
    print(f"Ingested {len(docs)} vendor profile docs into 'vendor_profiles'.")

def ingest_properties(db_session):
    from database.models import Property
    collection = get_collection("property_context")
    properties = db_session.query(Property).all()
    if not properties:
        print("No properties to ingest")
        return
    docs, ids, metadatas = [],[],[]
    for prop in properties:
        text = f"Property: {prop.address}. Details: {prop.unit_details}"
        docs.append(text)
        ids.append(f"property-{prop.id}")
        metadatas.append({"property_id": prop.id, "address": prop.address})
    embeddings = embed_texts(docs)
    collection.upsert(ids = ids, documents=docs, embeddings=embeddings, metadatas=metadatas)
    print(f"Ingested {len(docs)} property docs into 'property_context'.")

def ingest_all(db):
    ingest_vendor_jobs(db)
    ingest_vendor_profiles(db)
    ingest_properties(db)
    print("Ingested all")