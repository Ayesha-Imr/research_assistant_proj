"""
Scraping and summarization service for extracting structured data from URLs.
"""
import os
import requests
from typing import List, Dict, Optional
from bs4 import BeautifulSoup
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def _scrape_webpage(url: str, timeout: int = 10) -> Optional[Dict[str, str]]:
    """
    Scrape text content and title from a webpage.
    
    Args:
        url: The URL to scrape
        timeout: Request timeout in seconds
        
    Returns:
        Dictionary with 'title' and 'text' keys, or None if scraping fails
    """
    try:
        # Set headers to mimic a browser request
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        # Download webpage content
        response = requests.get(url, headers=headers, timeout=timeout)
        response.raise_for_status()
        
        # Parse HTML with BeautifulSoup
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Extract title
        title = soup.title.string.strip() if soup.title else "No Title"
        
        # Extract text from paragraph tags
        paragraphs = soup.find_all('p')
        text_content = ' '.join([p.get_text().strip() for p in paragraphs if p.get_text().strip()])
        
        # Check if we got meaningful content
        if not text_content or len(text_content) < 100:
            return None
        
        return {
            'title': title,
            'text': text_content
        }
        
    except requests.exceptions.Timeout:
        return None
    except requests.exceptions.RequestException as e:
        return None
    except Exception as e:
        return None


def _summarize_text(text: str, title: str) -> str:
    """
    Summarize scraped text using LLM.
    
    Args:
        text: The text content to summarize
        title: The page title for context
        
    Returns:
        A concise 1-2 sentence summary
    """
    try:
        # Initialize Gemini model for summarization
        llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            temperature=0.3,  # Lower temperature for more focused summaries
            google_api_key=os.getenv("GEMINI_API_KEY")
        )
        
        # Truncate text if too long (to avoid token limits)
        max_chars = 4000
        truncated_text = text[:max_chars] if len(text) > max_chars else text
        
        # Prompt for summarization
        prompt = f"""Summarize the following webpage content in 1-2 concise sentences. 
Focus on the main topic and key information.

Title: {title}

Content: {truncated_text}

Summary:"""
        
        # Get summary from LLM
        response = llm.invoke(prompt)
        summary = response.content.strip()
        
        return summary
        
    except Exception as e:
        # Return a fallback summary
        return f"Content from: {title}"


def scrape_and_summarize(urls: List[str]) -> List[Dict[str, str]]:
    """
    Main scraping service function that processes URLs and extracts structured data.
    
    This function:
    1. Scrapes each URL to extract title and text content
    2. Summarizes the content using an LLM
    3. Compiles results into structured dictionaries
    4. Handles errors gracefully for each URL
    
    Args:
        urls: List of URLs to scrape and summarize
        
    Returns:
        List of dictionaries with 'title', 'summary', and 'source_url' keys
    """
    results = []
    
    for idx, url in enumerate(urls, 1):
        print(f"\n[{idx}/{len(urls)}] {url}")
        
        try:
            # Step 1: Scrape the webpage
            print(f"  Scraping...")
            scraped_data = _scrape_webpage(url)
            
            if scraped_data is None:
                print(f"  ✗ Scraping failed")
                continue
            
            print(f"  ✓ Scraped: {scraped_data['title'][:50]}...")
            
            # Step 2: Summarize the content
            print(f"  Generating summary...")
            summary = _summarize_text(
                text=scraped_data['text'],
                title=scraped_data['title']
            )
            
            # Step 3: Structure the data
            result = {
                'title': scraped_data['title'],
                'summary': summary,
                'source_url': url
            }
            
            results.append(result)
            print(f"  ✓ Complete")
            
        except Exception as e:
            # Catch any unexpected errors and continue
            print(f"  ✗ Error: {str(e)}")
            continue
    
    print(f"\nResults: {len(results)}/{len(urls)} URLs successfully processed\n")
    
    return results
