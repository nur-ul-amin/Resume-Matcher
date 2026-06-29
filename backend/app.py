import os
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import parser
import embedding
import database
import matcher
import llm

app = FastAPI(title="AI Resume Matcher")

# Allow frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this to the frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class JobDescription(BaseModel):
    text: str

@app.post("/upload_resume/")
async def upload_resume(
    candidate_name: str = Form(...),
    file: UploadFile = File(...)
):
    """
    Parses a PDF resume, chunks it into sections, generates embeddings,
    and stores them in Qdrant.
    """
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
        
    pdf_bytes = await file.read()
    
    try:
        # 1. Parse text from PDF
        text = parser.extract_text_from_pdf(pdf_bytes)
        
        # 2. Chunk into sections
        sections = parser.chunk_resume_into_sections(text)
        
        # 3. Generate Embeddings for each section
        section_names = list(sections.keys())
        section_texts = list(sections.values())
        vectors = embedding.get_embeddings(section_texts)
        
        embeddings_dict = {
            name: vector for name, vector in zip(section_names, vectors)
        }
        
        # 4. Store in Qdrant
        # We use candidate_name as ID for simplicity here, but a real UUID is better
        candidate_id = candidate_name.lower().replace(" ", "_")
        database.store_resume_sections(candidate_id, candidate_name, sections, embeddings_dict)
        
        return {"message": f"Resume for {candidate_name} processed and stored successfully."}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/match/")
async def match_candidates(job: JobDescription):
    """
    Takes a job description, finds the best matching resumes, and returns a ranked list.
    """
    if not job.text.strip():
        raise HTTPException(status_code=400, detail="Job description cannot be empty.")
        
    # 1. Embed job description
    job_vector = embedding.get_embedding(job.text)
    
    # 2. Search Qdrant for matching sections
    search_results = database.search_job_description(job_vector, limit=20)
    
    # We might get multiple sections for the same candidate. We need to aggregate.
    candidate_hits = {}
    for hit in search_results:
        c_id = hit["candidate_id"]
        if c_id not in candidate_hits:
            candidate_hits[c_id] = []
        candidate_hits[c_id].append(hit)
        
    # 3. Analyze matches and generate AI summaries
    results = []
    for c_id, hits in candidate_hits.items():
        analysis = matcher.analyze_match(job.text, hits)
        
        # Generate AI Summary for the top matches
        # We concatenate the relevant sections to give the LLM context
        resume_context = "\n".join([h["text"] for h in hits])
        ai_summary = llm.generate_ai_summary(
            resume_text=resume_context,
            job_description=job.text,
            missing_skills=analysis["missing_skills"],
            score=analysis["score"] / 100.0
        )
        
        results.append({
            "candidate_id": c_id,
            "candidate_name": analysis["candidate_name"],
            "score": analysis["score"],
            "matched_skills": analysis["matched_skills"],
            "missing_skills": analysis["missing_skills"],
            "ai_summary": ai_summary,
            "relevant_sections": analysis["relevant_sections"]
        })
        
    # Sort by score descending
    results.sort(key=lambda x: x["score"], reverse=True)
    
    return {"matches": results}

@app.delete("/clear_data/")
async def clear_data():
    """Clears all vectors from the database."""
    database.delete_all_data()
    return {"message": "All database records deleted."}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
