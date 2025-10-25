"""
Main FastAPI application entry point.
"""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
import os

# Import the research router
from app.routes.research import router as research_router

# Create FastAPI application instance
app = FastAPI(
    title="AI Research Assistant",
    description="FastAPI service for web scraping and research based on user queries. Returns results in CSV format.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)


# Mount static files directory for CSV downloads
# This creates a GET endpoint at /files/{filename}
files_dir = os.path.join(os.path.dirname(__file__), "files")
os.makedirs(files_dir, exist_ok=True)  # Ensure directory exists

app.mount("/files", StaticFiles(directory=files_dir), name="files")


# Include the research API router
# This makes the POST /api/research endpoint available
app.include_router(research_router)


@app.get("/", tags=["root"])
async def root():
    """
    Root endpoint - redirects to API documentation.
    """
    return RedirectResponse(url="/docs")


@app.get("/health", tags=["health"])
async def health_check():
    """
    Health check endpoint to verify the API is running.
    """
    return {
        "status": "healthy",
        "message": "AI Research Assistant API is running",
        "version": "1.0.0"
    }

