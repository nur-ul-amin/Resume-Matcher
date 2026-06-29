from fpdf import FPDF
import requests
import json
import time

def create_dummy_resume():
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    
    content = """
    Noor Amin
    Summary: Experienced Software Engineer specializing in AI and backend development.
    
    Skills:
    Python, FastAPI, Docker, SQL, Machine Learning, TensorFlow, NLP
    
    Experience:
    Software Engineer at TechCorp (2020 - Present)
    - Built microservices using FastAPI and Docker.
    - Implemented Vector Databases (Qdrant) for semantic search.
    - Trained Machine Learning models using TensorFlow.
    
    Education:
    BS in Computer Science
    """
    
    for line in content.split('\n'):
        pdf.cell(200, 10, txt=line.strip(), ln=True, align='L')
        
    pdf.output("dummy_resume.pdf")

def run_test():
    print("Creating dummy resume PDF...")
    create_dummy_resume()
    
    print("\n--- Testing Upload Endpoint ---")
    url = "http://localhost:8000/upload_resume/"
    with open("dummy_resume.pdf", "rb") as f:
        files = {"file": ("dummy_resume.pdf", f, "application/pdf")}
        data = {"candidate_name": "Noor Amin"}
        response = requests.post(url, files=files, data=data)
        
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    
    time.sleep(2) # Give it a second to ensure indexing
    
    print("\n--- Testing Match Endpoint ---")
    match_url = "http://localhost:8000/match/"
    job_desc = {
        "text": "Looking for a Backend Developer with strong Python skills, experience with FastAPI, and knowledge of Docker and Vector Databases."
    }
    response = requests.post(match_url, json=job_desc)
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

if __name__ == "__main__":
    run_test()
