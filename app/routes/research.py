"""
Research API endpoint routes.
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional

# Import services
from app.services.search_service import search_urls
from app.services.scrape_service import scrape_and_summarize
from app.services.csv_service import generate_csv


# Define request/response models
class ResearchRequest(BaseModel):
    """Request model for research endpoint."""
    query: str = Field(
        ...,
        description="The research query to process",
        min_length=3,
        example="Top AI chip startups founded after 2020"
    )


class ResearchResponse(BaseModel):
    """Response model for research endpoint."""
    status: str = Field(
        description="Status of the request",
        example="success"
    )
    download_url: str = Field(
        description="URL to download the generated CSV file",
        example="/files/research_result_20251026_143052.csv"
    )
    message: Optional[str] = Field(
        None,
        description="Additional information about the result",
        example="Successfully processed 12 URLs"
    )


# Create API router
router = APIRouter(prefix="/api", tags=["research"])


@router.post("/research", response_model=ResearchResponse)
async def research(request: ResearchRequest):
    """
    Process a research query and generate a CSV report.
    
    This endpoint orchestrates the complete research workflow:
    1. Generates optimized search queries and fetches URLs
    2. Scrapes and summarizes content from each URL
    3. Generates a CSV report with the findings
    
    Args:
        request: ResearchRequest containing the user's query
        
    Returns:
        ResearchResponse with download URL for the generated CSV
        
    Raises:
        HTTPException: If any step in the workflow fails
    """
    try:
        print(f"\n{'='*60}")
        print(f"NEW RESEARCH REQUEST")
        print(f"Query: {request.query}")
        print(f"{'='*60}\n")
        
        # Step 1: Search for URLs
        print("STEP 1: Searching for URLs...")
        urls = search_urls(request.query)
        
        if not urls:
            raise HTTPException(
                status_code=404,
                detail="No URLs found for the given query. Please try a different search query."
            )
        
        print(f"✓ Found {len(urls)} URLs\n")
        
        # Step 2: Scrape and summarize content
        print("STEP 2: Scraping and summarizing content...")
        structured_data = scrape_and_summarize(urls)
        
        if not structured_data:
            raise HTTPException(
                status_code=500,
                detail="Failed to scrape any content from the URLs. All URLs were inaccessible or had insufficient content."
            )
        
        print(f"✓ Successfully processed {len(structured_data)} pages\n")
        
        # Step 3: Generate CSV file
        print("STEP 3: Generating CSV report...")
        filename = generate_csv(structured_data)
        print(f"✓ CSV generated: {filename}\n")
        
        # Step 4: Formulate response
        download_url = f"/files/{filename}"
        
        response = ResearchResponse(
            status="success",
            download_url=download_url,
            message=f"Successfully processed {len(structured_data)} out of {len(urls)} URLs"
        )
        
        print(f"{'='*60}")
        print(f"RESEARCH COMPLETE")
        print(f"Download URL: {download_url}")
        print(f"{'='*60}\n")
        
        return response
        
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
        
    except ValueError as e:
        # Handle validation errors from services
        raise HTTPException(
            status_code=400,
            detail=f"Invalid data: {str(e)}"
        )
        
    except Exception as e:
        # Handle unexpected errors
        print(f"\n✗ ERROR: {str(e)}\n")
        raise HTTPException(
            status_code=500,
            detail=f"An unexpected error occurred: {str(e)}"
        )
