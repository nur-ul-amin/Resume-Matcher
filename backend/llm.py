import os
from google import genai
# pyrefly: ignore [missing-import]
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

# Initialize the client. 
# It will look for the GEMINI_API_KEY environment variable.
try:
    # If API key is not present, this might fail or the API call will fail later.
    client = genai.Client()
    HAS_LLM = True
except Exception:
    client = None
    HAS_LLM = False

def generate_ai_summary(resume_text: str, job_description: str, missing_skills: list, score: float) -> str:
    """
    Generates an AI summary explaining the match and providing suggestions.
    """
    if not HAS_LLM or not os.getenv("GEMINI_API_KEY"):
        # Fallback if no API key is provided
        return (
            "We noticed you don't have a Gemini API key configured. \n\n"
            f"Your resume matches the job description with a score of {int(score * 100)}%. "
            "To improve your chances, consider adding the missing skills to your resume: "
            f"{', '.join(missing_skills) if missing_skills else 'None missing!'}. "
            "\n\n(Configure GEMINI_API_KEY in the .env file to enable AI-generated insights!)"
        )
        
    prompt = f"""
You are an expert technical recruiter and resume reviewer.

Analyze this candidate based on their resume and the job description.

Job Description:
{job_description}

Candidate Resume Context:
{resume_text}

Candidate Match Score: {int(score * 100)}%
Missing Skills identified: {', '.join(missing_skills) if missing_skills else 'None'}

Provide a brief, professional summary explaining:
1. Why they are a strong or weak match.
2. What specific improvements they can make to their resume.
3. How they can bridge the gap for the missing skills.

Keep it under 150 words. Format it nicely with markdown.
"""

    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )
        return response.text
    except Exception as e:
        return f"Failed to generate AI summary: {str(e)}"
