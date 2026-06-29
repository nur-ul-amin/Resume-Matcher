import fitz  # PyMuPDF
import re

def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """Extracts all text from a PDF."""
    text = ""
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        for page in doc:
            text += page.get_text() + "\n"
    return text

def chunk_resume_into_sections(text: str) -> dict:
    """
    Chunks a resume into logical sections based on common headings.
    Returns a dictionary mapping section names to text content.
    """
    sections = {
        "summary": "",
        "skills": "",
        "experience": "",
        "education": "",
        "projects": "",
        "certifications": "",
        "other": ""
    }
    
    # Common headers to look for (case-insensitive)
    headers_regex = r"(?i)^(summary|objective|skills|core competencies|experience|work history|employment|education|academic|projects|certifications|achievements)\b"
    
    current_section = "summary" # Default starting section
    
    lines = text.split('\n')
    for line in lines:
        clean_line = line.strip()
        if not clean_line:
            continue
            
        # Check if the line might be a section header
        # Usually headers are short and match our keywords
        if len(clean_line) < 50 and re.match(headers_regex, clean_line):
            header = re.match(headers_regex, clean_line).group(1).lower()
            
            if "skill" in header or "competencies" in header:
                current_section = "skills"
            elif "experience" in header or "work" in header or "employment" in header:
                current_section = "experience"
            elif "education" in header or "academic" in header:
                current_section = "education"
            elif "project" in header:
                current_section = "projects"
            elif "cert" in header or "achieve" in header:
                current_section = "certifications"
            elif "summary" in header or "objective" in header:
                current_section = "summary"
            else:
                current_section = "other"
                
            sections[current_section] += clean_line + "\n"
        else:
            sections[current_section] += clean_line + "\n"
            
    # Clean up empty sections
    return {k: v.strip() for k, v in sections.items() if v.strip()}
