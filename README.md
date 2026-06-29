# AI Resume Matcher

An advanced web application that automates the screening of candidate resumes against job descriptions using Natural Language Processing, Vector Embeddings, and Retrieval-Augmented Generation (RAG). 

This project is built to demonstrate industry-standard artificial intelligence concepts by utilizing modern technologies to solve real-world recruitment challenges.

## Architecture

The system is composed of two primary layers:

1. **Backend (Python & FastAPI)**
   - **PDF Processing**: Extracts and sections resume text using PyMuPDF.
   - **Embedding Generation**: Converts text into dense 384-dimensional vectors utilizing Sentence Transformers (`all-MiniLM-L6-v2`).
   - **Vector Database**: Implements Qdrant to store and query candidate vectors via Cosine Similarity.
   - **LLM Integration**: Leverages the Gemini API (via google-genai) to generate human-readable explanations of the match score and actionable feedback.

2. **Frontend (React)**
   - Developed using Vite for optimal performance.
   - Designed with premium CSS, avoiding generic styling and utilizing modern glassmorphism UI patterns.
   - Features drag-and-drop resume uploading and real-time visualization of skill gaps and matching metrics.

## Getting Started

Follow the instructions below to set up the project locally.

### Prerequisites
- Python 3.10+
- Node.js 18+

### Backend Setup
1. Navigate to the `backend` directory.
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use: .\venv\Scripts\activate
   ```
3. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Configure the environment variables:
   - Create a `.env` file in the `backend` directory.
   - Add your Gemini API key: `GEMINI_API_KEY=your_api_key_here`
5. Run the server:
   ```bash
   python app.py
   ```
   The backend will be available at `http://localhost:8000`.

### Frontend Setup
1. Navigate to the `frontend` directory.
2. Install the dependencies:
   ```bash
   npm install
   ```
3. Run the development server:
   ```bash
   npm run dev
   ```
   The frontend will be available at `http://localhost:5173`.

## Usage
1. Open the frontend dashboard.
2. Enter a candidate name and upload their resume in PDF format.
3. Paste the target job description into the analysis panel.
4. Click Analyze to review the match score, identified skill gaps, and the AI-generated assessment.

## Project Structure
- `/backend`: Contains the FastAPI application, vector database integration, NLP parsers, and LLM controllers.
- `/frontend`: Contains the React dashboard components and styling configurations.
- `qdrant_data`: A local directory automatically generated to house the Qdrant vector database collections.
