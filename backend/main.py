from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import os
from dotenv import load_dotenv

# Load .env from parent directory
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(base_dir, ".env"))

from graph import create_recommendation_graph

load_dotenv()

app = FastAPI(title="Movie Recommender API")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request model
class RecommendRequest(BaseModel):
    query: str

# Response model
class RecommendResponse(BaseModel):
    recommendations: str
    sources: Optional[list] = None

# Initialize the graph
recommendation_graph = create_recommendation_graph()

@app.get("/")
async def root():
    return {"message": "Movie Recommender API is running"}

@app.post("/api/recommend", response_model=RecommendResponse)
async def recommend_movies(request: RecommendRequest):
    try:
        # Invoke the LangGraph workflow with proper initial state
        result = recommendation_graph.invoke({
            "query": request.query,
            "context": "",
            "recommendations": "",
            "sources": []
        })
        
        return RecommendResponse(
            recommendations=result.get("recommendations", "No recommendations found"),
            sources=[str(s) for s in result.get("sources", [])]
        )
    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        print(f"Error: {error_detail}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)