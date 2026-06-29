import React, { useState, useRef } from 'react';
import { UploadCloud, FileText, CheckCircle, XCircle, Search, Star, Play, Activity } from 'lucide-react';
import ReactMarkdown from 'react-markdown';

function App() {
  const [candidateName, setCandidateName] = useState('');
  const [resumeFile, setResumeFile] = useState(null);
  const [jobDescription, setJobDescription] = useState('');
  const [isUploading, setIsUploading] = useState(false);
  const [isMatching, setIsMatching] = useState(false);
  const [matches, setMatches] = useState([]);
  const [error, setError] = useState(null);
  
  const fileInputRef = useRef(null);
  const API_URL = 'http://localhost:8000';

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setResumeFile(e.target.files[0]);
      if (!candidateName) {
        // Simple heuristic to get a name from filename
        const name = e.target.files[0].name.replace('.pdf', '').replace(/[-_]/g, ' ');
        setCandidateName(name);
      }
    }
  };

  const handleUploadClick = () => {
    fileInputRef.current?.click();
  };

  const uploadResume = async () => {
    if (!resumeFile) {
      setError("Please select a resume file first.");
      return;
    }
    if (!candidateName.trim()) {
      setError("Please enter a candidate name.");
      return;
    }
    
    setError(null);
    setIsUploading(true);
    
    const formData = new FormData();
    formData.append('file', resumeFile);
    formData.append('candidate_name', candidateName);
    
    try {
      const response = await fetch(`${API_URL}/upload_resume/`, {
        method: 'POST',
        body: formData,
      });
      
      if (!response.ok) {
        throw new Error("Failed to upload resume.");
      }
      
      const data = await response.json();
      alert(data.message || "Resume uploaded successfully!");
      setResumeFile(null);
      setCandidateName('');
      if (fileInputRef.current) fileInputRef.current.value = "";
    } catch (err) {
      setError(err.message);
    } finally {
      setIsUploading(false);
    }
  };

  const analyzeMatch = async () => {
    if (!jobDescription.trim()) {
      setError("Please enter a job description to match against.");
      return;
    }
    
    setError(null);
    setIsMatching(true);
    setMatches([]);
    
    try {
      const response = await fetch(`${API_URL}/match/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ text: jobDescription }),
      });
      
      if (!response.ok) {
        throw new Error("Failed to fetch matches.");
      }
      
      const data = await response.json();
      setMatches(data.matches);
    } catch (err) {
      setError(err.message);
    } finally {
      setIsMatching(false);
    }
  };

  return (
    <div className="fade-in">
      <h1>AI Resume Matcher</h1>
      <p className="subtitle">Discover top talent in seconds with semantic vector search & AI</p>
      
      {error && (
        <div className="glass-panel fade-in" style={{ borderColor: 'var(--error)', marginBottom: '2rem' }}>
          <p style={{ color: 'var(--error)', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <XCircle size={20} /> {error}
          </p>
        </div>
      )}

      <div className="dashboard-grid">
        {/* Upload Section */}
        <div className="glass-panel">
          <h2><FileText className="text-primary" /> Upload Resume</h2>
          
          <div className="input-group">
            <label className="input-label">Candidate Name</label>
            <input 
              type="text" 
              className="text-input" 
              placeholder="e.g. Noor Amin" 
              value={candidateName}
              onChange={(e) => setCandidateName(e.target.value)}
            />
          </div>

          <div className="upload-zone" onClick={handleUploadClick}>
            <UploadCloud className="upload-icon" />
            <p className="upload-text">
              {resumeFile ? resumeFile.name : "Click or drag PDF here"}
            </p>
            <p className="upload-subtext">Supports PDF format</p>
            <input 
              type="file" 
              accept=".pdf" 
              ref={fileInputRef} 
              onChange={handleFileChange}
            />
          </div>
          
          <div style={{ marginTop: '1.5rem' }}>
            <button 
              className="btn-primary" 
              onClick={uploadResume}
              disabled={isUploading || !resumeFile}
            >
              {isUploading ? <span className="loader"></span> : 'Process & Vectorize'}
            </button>
          </div>
        </div>

        {/* Job Description Section */}
        <div className="glass-panel">
          <h2><Search className="text-secondary" /> Job Requirements</h2>
          
          <div className="input-group">
            <label className="input-label">Paste Job Description</label>
            <textarea 
              className="text-input textarea-input" 
              placeholder="Looking for a Python developer with experience in FastAPI, Docker, and Vector Databases..."
              value={jobDescription}
              onChange={(e) => setJobDescription(e.target.value)}
            ></textarea>
          </div>

          <button 
            className="btn-primary" 
            onClick={analyzeMatch}
            disabled={isMatching || !jobDescription.trim()}
            style={{ background: 'linear-gradient(135deg, var(--secondary), #f43f5e)' }}
          >
            {isMatching ? <span className="loader"></span> : 'Analyze Matches'}
          </button>
        </div>
      </div>

      {/* Results Section */}
      {matches.length > 0 && (
        <div className="fade-in">
          <h2 style={{ marginTop: '3rem', justifyContent: 'center' }}>
            <Star style={{ color: '#fbbf24' }} /> Ranked Candidates
          </h2>
          
          <div className="dashboard-grid">
            {matches.map((match, idx) => (
              <div key={idx} className={`glass-panel fade-in ${idx === 0 ? 'full-width' : ''}`} style={{ animationDelay: `${idx * 0.1}s` }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '2rem' }}>
                  
                  <div style={{ flex: '1' }}>
                    <h3 style={{ fontSize: '1.8rem', color: idx === 0 ? 'var(--primary)' : 'var(--text-main)' }}>
                      #{idx + 1} {match.candidate_name}
                    </h3>
                    
                    <div style={{ marginTop: '1.5rem' }}>
                      <p style={{ fontWeight: '600', marginBottom: '0.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                        <CheckCircle size={18} color="var(--success)" /> Matched Skills
                      </p>
                      <div className="skills-container">
                        {match.matched_skills.length > 0 ? match.matched_skills.map(s => (
                          <span key={s} className="badge match">{s}</span>
                        )) : <span style={{color: 'var(--text-muted)'}}>None found</span>}
                      </div>
                    </div>
                    
                    <div style={{ marginTop: '1.5rem' }}>
                      <p style={{ fontWeight: '600', marginBottom: '0.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                        <XCircle size={18} color="var(--error)" /> Missing Skills
                      </p>
                      <div className="skills-container">
                        {match.missing_skills.length > 0 ? match.missing_skills.map(s => (
                          <span key={s} className="badge missing">{s}</span>
                        )) : <span style={{color: 'var(--text-muted)'}}>Perfect match!</span>}
                      </div>
                    </div>
                  </div>
                  
                  <div className="score-container" style={{ minWidth: '200px' }}>
                    <div className="score-circle" style={{ '--score': `${match.score}%` }}>
                      <span className="score-value">{match.score}%</span>
                    </div>
                    <span className="score-label">Match Score</span>
                  </div>
                </div>

                {match.ai_summary && (
                  <div style={{ marginTop: '2rem', padding: '1.5rem', background: 'rgba(0,0,0,0.3)', borderRadius: '12px' }}>
                    <p style={{ fontWeight: '600', marginBottom: '0.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                      <Activity size={18} color="var(--secondary)" /> AI Summary
                    </p>
                    <div className="ai-summary">
                      <ReactMarkdown>{match.ai_summary}</ReactMarkdown>
                    </div>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
