import re

# A basic list of common tech skills for the mock skill extraction
COMMON_SKILLS = [
    "python", "java", "c++", "c#", "javascript", "typescript", "react", "angular", "vue",
    "node.js", "express", "fastapi", "django", "flask", "spring", "aws", "azure", "gcp",
    "docker", "kubernetes", "sql", "mysql", "postgresql", "mongodb", "tensorflow", "pytorch",
    "machine learning", "deep learning", "nlp", "computer vision", "git", "linux", "html", "css",
    "tailwind", "pandas", "numpy", "scikit-learn"
]

def extract_skills(text: str) -> set:
    """
    Extracts recognizable skills from text.
    In a production system, this could use NER (spaCy) or an LLM.
    """
    text_lower = text.lower()
    found_skills = set()
    
    for skill in COMMON_SKILLS:
        # Check for whole word match
        pattern = r'\b' + re.escape(skill) + r'\b'
        if re.search(pattern, text_lower):
            found_skills.add(skill)
            
    return found_skills

def analyze_match(job_description: str, search_results: list) -> dict:
    """
    Analyzes the match between a job description and the retrieved resume sections.
    """
    if not search_results:
        return {
            "score": 0,
            "matched_skills": [],
            "missing_skills": [],
            "candidate_name": "Unknown",
            "relevant_sections": []
        }
        
    # Combine the text of the matched sections to represent the "relevant" parts of the resume
    combined_resume_text = " ".join([hit["text"] for hit in search_results])
    
    # Calculate an aggregated score.
    # Qdrant cosine similarity returns -1 to 1. We'll map it roughly to 0-100%.
    # Usually related text has a score > 0.3. Let's take the average of the top hits.
    avg_score = sum(hit["score"] for hit in search_results) / len(search_results)
    
    # Normalize score a bit for display (this is a heuristic for demo purposes)
    normalized_score = max(0, min(100, int((avg_score * 100) + 15))) # Boost slightly so it doesn't look too low
    
    job_skills = extract_skills(job_description)
    resume_skills = extract_skills(combined_resume_text)
    
    matched_skills = list(job_skills.intersection(resume_skills))
    missing_skills = list(job_skills.difference(resume_skills))
    
    # If the job description didn't mention specific skills in our list, 
    # we don't want to show empty lists.
    
    return {
        "score": normalized_score,
        "matched_skills": [s.title() for s in matched_skills],
        "missing_skills": [s.title() for s in missing_skills],
        "candidate_name": search_results[0]["candidate_name"],
        "relevant_sections": [
            {"section": hit["section"], "score": hit["score"]} 
            for hit in search_results
        ]
    }
