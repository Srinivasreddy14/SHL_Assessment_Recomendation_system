import os
from typing import List
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from dotenv import load_dotenv
from rag_engine import SHLAdvisor

load_dotenv()

app = FastAPI(title="SHL Assessment API")

# Mount Static & Templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Initialize Engine
DATASET_PATH = "dataset/Gen_AI Dataset.xlsx"
advisor = SHLAdvisor(DATASET_PATH)

@app.on_event("startup")
async def startup_event():
    try:
        advisor.initialize()
    except Exception as e:
        print(f"Startup Error: {e}")

# --- STRICT API MODELS ---
class Assessment(BaseModel):
    url: str
    name: str
    adaptive_support: str
    description: str
    duration: int
    remote_support: str
    test_type: List[str]

class RecommendResponse(BaseModel):
    recommended_assessments: List[Assessment]

class QueryRequest(BaseModel):
    query: str

# --- ENDPOINTS ---

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# 1. Health Check (Matches Appendix 2)
@app.get("/health")
async def health_check():
    return {"status": "healthy"}

# 2. Recommendation Endpoint (Matches Appendix 2)
@app.post("/recommend", response_model=RecommendResponse)
async def recommend(request: QueryRequest):
    if not request.query:
        raise HTTPException(status_code=400, detail="Query is required")
    
    return advisor.get_recommendations(request.query)