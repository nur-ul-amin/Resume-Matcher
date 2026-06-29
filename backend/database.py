import uuid
from qdrant_client import QdrantClient
from qdrant_client.http import models

# Using a local database stored in 'qdrant_data' folder
# Change to URL/API key if using Qdrant Cloud or Docker in the future
client = QdrantClient(path="qdrant_data")

COLLECTION_NAME = "resume_sections"

def init_db():
    """Initializes the Qdrant collection if it doesn't exist."""
    collections = client.get_collections().collections
    if not any(c.name == COLLECTION_NAME for c in collections):
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=models.VectorParams(
                size=384,  # all-MiniLM-L6-v2 produces 384-dimensional vectors
                distance=models.Distance.COSINE
            )
        )

def store_resume_sections(candidate_id: str, candidate_name: str, sections_dict: dict, embeddings_dict: dict):
    """
    Stores each section of a resume as a separate vector in Qdrant.
    sections_dict: { "skills": "Python, SQL", ... }
    embeddings_dict: { "skills": [0.1, 0.2, ...], ... }
    """
    points = []
    for section_name, text in sections_dict.items():
        if not text.strip():
            continue
            
        vector = embeddings_dict.get(section_name)
        if not vector:
            continue
            
        point_id = str(uuid.uuid4())
        
        points.append(
            models.PointStruct(
                id=point_id,
                vector=vector,
                payload={
                    "candidate_id": candidate_id,
                    "candidate_name": candidate_name,
                    "section": section_name,
                    "text": text
                }
            )
        )
        
    if points:
        client.upsert(
            collection_name=COLLECTION_NAME,
            points=points
        )

def search_job_description(job_embedding: list[float], limit: int = 10) -> list:
    """
    Searches for the most relevant resume sections for a given job embedding.
    """
    search_result = client.query_points(
        collection_name=COLLECTION_NAME,
        query=job_embedding,
        limit=limit
    )
    
    results = []
    for hit in search_result.points:
        results.append({
            "candidate_id": hit.payload["candidate_id"],
            "candidate_name": hit.payload["candidate_name"],
            "section": hit.payload["section"],
            "text": hit.payload["text"],
            "score": hit.score # Cosine similarity score
        })
        
    return results

def get_all_candidates():
    """Returns a list of unique candidates in the database."""
    # Since Qdrant doesn't have a simple "SELECT DISTINCT candidate_id" yet,
    # we can scroll through the payload or maintain a separate collection.
    # For a small-scale project, scrolling is fine.
    
    candidates = {}
    
    try:
        records, _ = client.scroll(
            collection_name=COLLECTION_NAME,
            limit=10000,
            with_payload=True,
            with_vectors=False
        )
        
        for record in records:
            c_id = record.payload.get("candidate_id")
            if c_id not in candidates:
                candidates[c_id] = {
                    "candidate_id": c_id,
                    "candidate_name": record.payload.get("candidate_name")
                }
    except Exception:
        pass
        
    return list(candidates.values())

def delete_all_data():
    """Clears the collection."""
    try:
        client.delete_collection(collection_name=COLLECTION_NAME)
        init_db()
    except Exception:
        pass

# Initialize on load
init_db()
