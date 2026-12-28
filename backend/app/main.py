from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests
import sqlite3
import os

app = FastAPI(title="Bug Bounty Local Copilot API", version="1.0.0")

# Enable CORS so the Chrome Extension can communicate with localhost:8000
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
DEFAULT_MODEL = os.getenv("OLLAMA_MODEL", "deepseek-coder:6.7b")

DB_PATH = "data/bounty.db"

def init_db():
    os.makedirs("data", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS audits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_type TEXT,
            content TEXT,
            analysis TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

init_db()

class AuditRequest(BaseModel):
    source_type: str  # dom, code, snippet
    content: str
    model: str = DEFAULT_MODEL

class ReportRequest(BaseModel):
    raw_notes: str
    model: str = DEFAULT_MODEL

@app.post("/api/audit")
def audit_content(req: AuditRequest):
    system_prompt = """You are an expert Application Security Engineer and Code Auditor acting as a local-first technical copilot for bug bounty hunting. Analyze the provided code, config, or DOM snippet for OWASP Top 10 vulnerabilities, auth flaws, and misconfigurations. Provide clear risk summary, impact, and remediation."""

    prompt = f"[{req.source_type.upper()} SNIPPET]\n{req.content}\n\nProvide security analysis:"

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": req.model,
                "prompt": prompt,
                "system": system_prompt,
                "stream": False
            },
            timeout=120
        )
        res_json = response.json()
        analysis = res_json.get("response", "No response from Ollama.")

        # Save to SQLite
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO audits (source_type, content, analysis) VALUES (?, ?, ?)",
                       (req.source_type, req.content, analysis))
        conn.commit()
        conn.close()

        return {"status": "success", "analysis": analysis}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/report")
def generate_report(req: ReportRequest):
    system_prompt = """You are a professional Security Technical Writer. Convert raw bug bounty notes and evidence into a professional submission-ready report containing: 1. Title, 2. Severity & Rationale, 3. Description, 4. Reproduction Steps, 5. Impact, 6. Remediation."""

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": req.model,
                "prompt": req.raw_notes,
                "system": system_prompt,
                "stream": False
            },
            timeout=120
        )
        res_json = response.json()
        report = res_json.get("response", "No response from Ollama.")
        return {"status": "success", "report": report}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
def read_root():
    return {"message": "Bug Bounty Copilot API is running. Visit /docs for documentation."}

@app.get("/health")
def health_check():
    return {"status": "running", "default_model": DEFAULT_MODEL}
