import logging
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

try:
    from services.analyzer import analyze_html
    from models.violation import Violation
except ImportError:
    from backend.services.analyzer import analyze_html
    from backend.models.violation import Violation


app = FastAPI(title="ADA Compliance Checker", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalyzeRequest(BaseModel):
    """Request model for HTML analysis endpoint."""
    html: str


@app.post("/analyze", response_model=List[Violation])
async def analyze_html_endpoint(request: AnalyzeRequest):
    """
    Analyze HTML content for accessibility violations.
    
    Args:
        request: JSON object containing HTML string
        
    Returns:
        List of accessibility violations found
    """
    if not request.html or not request.html.strip():
        logger.warning("Analyze request received with empty or missing HTML content")
        raise HTTPException(
            status_code=400, 
            detail="HTML content is required and cannot be empty"
        )
    
    html_preview = request.html[:100] + "..." if len(request.html) > 100 else request.html
    logger.info(f"Analyze request received - HTML length: {len(request.html)}, Preview: {html_preview}")
    
    try:
        violations = analyze_html(request.html)
        logger.info(f"Analysis completed - {len(violations)} violations found")
        return violations
    except Exception as e:
        logger.error(f"Error during HTML analysis: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Error analyzing HTML: {str(e)}")


@app.get("/")
async def root():
    """Root endpoint - returns basic API info."""
    return {"message": "Backend is running"}


@app.get("/health")
async def health_check():
    """Health check endpoint for monitoring."""
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
