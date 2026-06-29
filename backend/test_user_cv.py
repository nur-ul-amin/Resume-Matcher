import requests
import json
import time
import os

def run_test():
    cv_path = r"C:\Users\LENOVO\Desktop\Docs and Certifaications\final_CV_noor.pdf"
    
    if not os.path.exists(cv_path):
        print(f"Error: Could not find CV at {cv_path}")
        return
        
    print(f"Testing Upload Endpoint with {cv_path}...")
    url = "http://localhost:8000/upload_resume/"
    
    try:
        with open(cv_path, "rb") as f:
            files = {"file": ("final_CV_noor.pdf", f, "application/pdf")}
            data = {"candidate_name": "Noor Amin"}
            response = requests.post(url, files=files, data=data)
            
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
    except Exception as e:
        print(f"Failed to upload: {e}")
        return
        
    print("\nGiving Qdrant a second to index...")
    time.sleep(2)
    
    print("\n--- Testing Match Endpoint ---")
    match_url = "http://localhost:8000/match/"
    job_desc = {
        "text": "Looking for a Backend Developer with strong Python skills, experience with Machine Learning, Computer Vision, and knowledge of Vector Databases."
    }
    
    try:
        response = requests.post(match_url, json=job_desc)
        print(f"Status Code: {response.status_code}")
        
        matches = response.json().get("matches", [])
        if matches:
            top_match = matches[0]
            print(f"Top Match: {top_match['candidate_name']} ({top_match['score']}%)")
            print(f"Matched Skills: {', '.join(top_match['matched_skills'])}")
            print(f"AI Summary:\n{top_match['ai_summary']}")
        else:
            print("No matches found.")
            print(response.json())
    except Exception as e:
        print(f"Failed to match: {e}")

if __name__ == "__main__":
    run_test()
