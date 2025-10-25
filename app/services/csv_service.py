"""
CSV generation service for creating downloadable reports.
"""
import os
import pandas as pd
from datetime import datetime
from typing import List, Dict


def generate_csv(data: List[Dict[str, str]]) -> str:
    """
    Generate a CSV file from structured research data.
    
    This function:
    1. Converts list of dictionaries to pandas DataFrame
    2. Generates a unique timestamped filename
    3. Saves the DataFrame to CSV in the app/files directory
    4. Returns the generated filename
    
    Args:
        data: List of dictionaries with 'title', 'summary', and 'source_url' keys
        
    Returns:
        The generated filename (without path)
        
    Raises:
        ValueError: If data is empty or invalid
    """
    # Validate input data
    if not data:
        raise ValueError("Cannot generate CSV: data is empty")
    
    if not isinstance(data, list):
        raise ValueError("Data must be a list of dictionaries")
    
    # Convert list of dictionaries to DataFrame
    df = pd.DataFrame(data)
    
    # Ensure required columns exist
    required_columns = ['title', 'summary', 'source_url']
    for col in required_columns:
        if col not in df.columns:
            raise ValueError(f"Missing required column: {col}")
    
    # Reorder columns for better readability
    df = df[['title', 'summary', 'source_url']]
    
    # Rename columns for CSV output
    df.columns = ['Title', 'Summary', 'Source URL']
    
    # Generate unique filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"research_result_{timestamp}.csv"
    
    # Determine the full file path
    # Get the app/files directory path
    current_dir = os.path.dirname(os.path.abspath(__file__))
    app_dir = os.path.dirname(current_dir)  # Go up one level from services to app
    files_dir = os.path.join(app_dir, 'files')
    
    # Ensure the files directory exists
    os.makedirs(files_dir, exist_ok=True)
    
    # Full path for the CSV file
    file_path = os.path.join(files_dir, filename)
    
    # Save DataFrame to CSV
    df.to_csv(file_path, index=False, encoding='utf-8')
    
    print(f"\n{'='*60}")
    print(f"CSV file generated successfully!")
    print(f"Filename: {filename}")
    print(f"Location: {file_path}")
    print(f"Rows: {len(df)}")
    print(f"{'='*60}\n")
    
    return filename
