from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from agents import build_workflow
import os

app = FastAPI(title="Cloud-Deployable Multi-Agent API System")

# Ensure API Key check at startup
if not os.environ.get("GOOGLE_API_KEY"):
    print("WARNING: GOOGLE_API_KEY environment variable is not set. Agents will fail.")

# Compile the graph on startup
pipeline = build_workflow()

class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    query: str
    response: str

@app.get("/")
def health_check():
    return {"status": "ok", "message": "Stateless Cloud Run Multi-Agent API is running."}

@app.post("/run-agent", response_model=QueryResponse)
async def run_agent(req: QueryRequest):
    """
    Executes the strict sequential agent pipeline: 
    root_agent -> comprehensive_researcher -> food_safety_inspector -> response_formatter
    """
    try:
        # 1. Initialize fresh stateless tool context
        initial_state = {
            "PROMPT": req.query,
            "mode": None,
            "research_data": None,
            "inspection_result": None,
            "final_response": None
        }
        
        # 2. Run the graph
        result_state = pipeline.invoke(initial_state)
        
        # 3. Return ONLY the final formatted response (no state leakage)
        return QueryResponse(
            query=req.query,
            response=result_state.get("final_response", "Error: No response generated.")
        )
    except Exception as e:
        # MUST NOT expose internal logs or file paths
        raise HTTPException(status_code=500, detail="An internal pipeline error occurred during execution.")

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8080))
    host = os.environ.get("HOST", "0.0.0.0")
    uvicorn.run(app, host=host, port=port)
