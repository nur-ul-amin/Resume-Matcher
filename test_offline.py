import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))
import parser
import embedding
import database
import matcher
import llm

def test_cv_locally():
    cv_path = r"C:\Users\LENOVO\Desktop\Docs and Certifaications\final_CV_noor.pdf"
    print(f"Reading CV: {cv_path}")
    
    with open(cv_path, "rb") as f:
        pdf_bytes = f.read()
        
    print("Parsing PDF...")
    text = parser.extract_text_from_pdf(pdf_bytes)
    
    print("\n--- Parsed CV Text Preview ---")
    print(text[:200] + "...")
    
    print("\nChunking into sections...")
    sections = parser.chunk_resume_into_sections(text)
    for k, v in sections.items():
        print(f" - {k}: {len(v)} chars")
        
    print("\nGenerating Embeddings (This might take a moment if downloading model)...")
    section_names = list(sections.keys())
    section_texts = list(sections.values())
    vectors = embedding.get_embeddings(section_texts)
    embeddings_dict = {
        name: vector for name, vector in zip(section_names, vectors)
    }
    
    print("Storing in Database...")
    database.store_resume_sections("noor_amin", "Noor Amin", sections, embeddings_dict)
    
    print("\nQuerying Database against Job Description...")
    job_desc = "Looking for a Backend Developer with strong Python skills, experience with Machine Learning, Computer Vision, and knowledge of Vector Databases."
    job_vector = embedding.get_embedding(job_desc)
    
    search_results = database.search_job_description(job_vector, limit=5)
    
    analysis = matcher.analyze_match(job_desc, search_results)
    
    print(f"\nMatch Score: {analysis['score']}%")
    print(f"Matched Skills: {', '.join(analysis['matched_skills'])}")
    print(f"Missing Skills: {', '.join(analysis['missing_skills'])}")
    
    print("\nGenerating AI Summary...")
    resume_context = "\n".join([h["text"] for h in search_results])
    ai_summary = llm.generate_ai_summary(
        resume_text=resume_context,
        job_description=job_desc,
        missing_skills=analysis["missing_skills"],
        score=analysis["score"] / 100.0
    )
    
    print(f"\nAI Summary:\n{ai_summary}")

if __name__ == "__main__":
    test_cv_locally()
