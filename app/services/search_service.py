"""
Search service for generating search queries and fetching URLs.
"""
import os
from typing import List
from pydantic import BaseModel, Field
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.tools import DuckDuckGoSearchResults
from langchain_community.utilities import DuckDuckGoSearchAPIWrapper
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class SearchQueries(BaseModel):
    """Schema for search query generation."""
    queries: List[str] = Field(
        description="List of 3 distinct, optimized search queries"
    )


def _generate_search_queries(user_query: str) -> List[str]:
    """
    Generate 3 optimized search queries from user's raw query using LLM.
    
    Args:
        user_query: The raw user query
        
    Returns:
        List of 3 optimized search queries
    """
    # Initialize Gemini model
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.0-flash",
        temperature=0.7,
        google_api_key=os.getenv("GEMINI_API_KEY")
    )
    
    # Create structured output model
    structured_llm = llm.with_structured_output(SearchQueries)
    
    # Prompt for search query generation
    prompt = f"""You are a search query optimization expert. Your task is to generate 3 distinct, 
optimized search engine queries based on the user's input query.

The queries should:
1. Be diverse in approach (e.g., different angles, specificity levels)
2. Be optimized for search engines (clear, concise, keyword-rich)
3. Help find the most relevant and up-to-date information

User Query: {user_query}

Generate 3 search queries:"""
    
    # Get structured response
    response = structured_llm.invoke(prompt)
    
    # Log generated queries
    print("\nGenerated Search Queries:")
    for i, query in enumerate(response.queries, 1):
        print(f"  {i}. {query}")
    
    return response.queries


def search_urls(user_query: str) -> List[str]:
    """
    Main search service function that generates queries and executes searches.
    
    This function:
    1. Generates 3 optimized search queries from the user's input
    2. Executes DuckDuckGo search for each query
    3. Collects and deduplicates URLs from all search results
    
    Args:
        user_query: The user's raw research query
        
    Returns:
        List of unique URLs from search results
    """
    # Step 1: Generate optimized search queries
    search_queries = _generate_search_queries(user_query)
    
    # Step 2: Execute searches and collect URLs
    all_urls = []
    
    # Configure DuckDuckGo search wrapper
    wrapper = DuckDuckGoSearchAPIWrapper(
        max_results=5,  # Get 5 results per query
        region="wt-wt",  # Worldwide
        time="y"  # Past year for recent results
    )
    
    # Create search tool with list output
    search_tool = DuckDuckGoSearchResults(
        api_wrapper=wrapper,
        output_format="list"
    )
    
    # Execute search for each query
    for query in search_queries:
        try:
            results = search_tool.invoke(query)
            
            # Extract URLs from results
            if isinstance(results, list):
                for result in results:
                    if isinstance(result, dict) and 'link' in result:
                        all_urls.append(result['link'])
            
            print(f"  ✓ Found {len(results)} results")
            
        except Exception as e:
            print(f"Error searching for '{query}': {str(e)}")
            continue
    
    # Step 3: Remove duplicates while preserving order
    unique_urls = list(dict.fromkeys(all_urls))
    
    print(f"\nTotal unique URLs: {len(unique_urls)}\n")
    return unique_urls
