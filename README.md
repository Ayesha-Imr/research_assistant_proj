# AI Research Assistant

A FastAPI application that performs web scraping based on user queries and returns research findings in CSV format. Leverages LangChain for orchestrating the scraping and data processing workflow.

## 📋 Overview

This application takes a research query from the user, uses LangChain with Google Gemini to generate optimized search queries, scrapes relevant information from web results, and generates a downloadable CSV report summarizing the findings.

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                       FastAPI Application                    │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  POST /api/research                                          │
│      ↓                                                       │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ 1. Search Service (search_service.py)                │  │
│  │    - Generates 3 optimized queries using Gemini LLM  │  │
│  │    - Executes DuckDuckGo searches                    │  │
│  │    - Returns unique list of URLs                     │  │
│  └──────────────────────────────────────────────────────┘  │
│      ↓                                                       │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ 2. Scrape Service (scrape_service.py)                │  │
│  │    - Downloads webpage content (requests)            │  │
│  │    - Extracts text with BeautifulSoup                │  │
│  │    - Summarizes content using Gemini LLM             │  │
│  │    - Returns structured data (title, summary, URL)   │  │
│  └──────────────────────────────────────────────────────┘  │
│      ↓                                                       │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ 3. CSV Service (csv_service.py)                      │  │
│  │    - Converts data to pandas DataFrame               │  │
│  │    - Generates timestamped filename                  │  │
│  │    - Saves CSV to app/files/                         │  │
│  │    - Returns filename                                │  │
│  └──────────────────────────────────────────────────────┘  │
│      ↓                                                       │
│  Returns: {"status": "success", "download_url": "/files/..."} │
│                                                              │
│  GET /files/{filename}                                       │
│      - Serves generated CSV files                            │
│                                                              │
└───────────![research_proj](https://github.com/user-attachments/assets/8e81c894-0327-41ff-956a-a61668b91926)
──────────────────────────────────────────────────┘

```

<img width="2965" height="2995" alt="research_proj" src="https://github.com/user-attachments/assets/02a57cfa-e716-434a-ad8b-d09a0c822807" />


## 📁 Project Structure

```
research_assistant_proj/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI application entry point
│   ├── routes/
│   │   ├── __init__.py
│   │   └── research.py            # POST /api/research endpoint
│   ├── services/
│   │   ├── __init__.py
│   │   ├── search_service.py      # URL search & query generation
│   │   ├── scrape_service.py      # Web scraping & summarization
│   │   └── csv_service.py         # CSV report generation
│   └── files/                      # Generated CSV files stored here
├── .env                            # Environment variables (API keys)
├── requirements.txt                # Python dependencies
└── README.md                       
```

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- Google Gemini API Key ([Get one here](https://aistudio.google.com/app/apikey))

### Installation

1. **Clone or navigate to the project directory**
   ```bash
   cd research_assistant_proj
   ```

2. **Create and activate a virtual environment**
   ```bash
   # Create virtual environment
   python -m venv venv
   
   # Activate it
   # On macOS/Linux:
   source venv/bin/activate
   
   # On Windows:
   venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```
   
   Or if using `uv`:
   ```bash
   uv pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   
   # Edit .env and add your Google API key
   # .env should contain:
   GEMINI_API_KEY=your_actual_api_key_here
   ```

### Running the Application

1. **Start the server**
   ```bash
   uvicorn app.main:app --reload
   ```
   
   The server will start at `http://127.0.0.1:8000`

2. **Access the API documentation**
   
   Open your browser and visit:
   - Swagger UI: `http://127.0.0.1:8000/docs`
   - ReDoc: `http://127.0.0.1:8000/redoc`

## 📖 API Usage

### 1. Submit a Research Query

**Endpoint:** `POST /api/research`

**Request:**
```bash
curl -X POST "http://127.0.0.1:8000/api/research" \
  -H "Content-Type: application/json" \
  -d '{"query": "Top AI chip startups founded after 2020"}'
```

**Response:**
```json
{
  "status": "success",
  "download_url": "/files/research_result_20251026_143052.csv",
  "message": "Successfully processed 12 out of 15 URLs"
}
```

### 2. Download the CSV Report

**Endpoint:** `GET /files/{filename}`

**Access in browser:**
```
http://127.0.0.1:8000/files/research_result_20251026_143052.csv
```

Or use curl:
```bash
curl -O "http://127.0.0.1:8000/files/research_result_20251026_143052.csv"
```

### 3. Health Check

**Endpoint:** `GET /health`

```bash
curl "http://127.0.0.1:8000/health"
```

## 📊 CSV Output Format

The generated CSV file contains three columns:

| Title | Summary | Source URL |
|-------|---------|------------|
| Groq | Startup building next-gen AI inference chips | https://example.com |
| Cerebras Systems | AI hardware firm developing wafer-scale processors | https://example2.com |

## 🔧 Configuration

### Environment Variables

- `GEMINI_API_KEY` - Your Google Gemini API key (required)

### Customization

You can modify the search and scraping behavior in the service files:

- **Search results per query**: Edit `max_results` in `app/services/search_service.py`
- **Request timeout**: Edit `timeout` parameter in `app/services/scrape_service.py`
- **Summary length**: Modify the prompt in `app/services/scrape_service.py`

## 🛠️ Tech Stack

- **FastAPI** - Modern web framework for APIs
- **LangChain** - LLM orchestration framework
- **Google Gemini** - LLM for query generation and summarization
- **DuckDuckGo** - Web search (no API key needed)
- **BeautifulSoup4** - HTML parsing and web scraping
- **Pandas** - CSV generation and data manipulation
- **Requests** - HTTP library for downloading webpages
- **Uvicorn** - ASGI server

## 🧪 Testing the Application

### Using Swagger UI (Recommended)

1. Go to `http://127.0.0.1:8000/docs`
2. Click on `POST /api/research`
3. Click "Try it out"
4. Enter your query in the request body:
   ```json
   {
     "query": "Top 5 generative AI startups working on video generation"
   }
   ```
5. Click "Execute"
6. Copy the `download_url` from the response
7. Visit `http://127.0.0.1:8000{download_url}` to download the CSV

### Using curl

```bash
# Submit research query
curl -X POST "http://127.0.0.1:8000/api/research" \
  -H "Content-Type: application/json" \
  -d '{"query": "Latest developments in quantum computing"}' \
  -o response.json

# Extract download URL and download file
# (Manual step - copy the download_url from response.json)
curl -O "http://127.0.0.1:8000/files/research_result_YYYYMMDD_HHMMSS.csv"
```

## 📝 Example Queries

- "Top AI chip startups founded after 2020"
- "Latest developments in quantum computing"
- "Best practices for microservices architecture"
- "Emerging trends in renewable energy 2024"
- "Top 5 generative AI startups working on video generation"

## ⚠️ Troubleshooting

### Common Issues

1. **"No module named 'app'"**
   - Make sure you're running `uvicorn` from the project root directory
   - Use: `uvicorn app.main:app --reload`

2. **"GEMINI_API_KEY not found"**
   - Ensure `.env` file exists in the project root
   - Check that `GEMINI_API_KEY` is set correctly
   - Verify the `.env` file is not named `.env.txt`

3. **"No URLs found for the given query"**
   - Try a different, more specific query
   - Check your internet connection
   - DuckDuckGo might be rate-limiting (wait a minute and try again)

4. **"Failed to scrape any content"**
   - All URLs might be blocked or inaccessible
   - Try a different query to get different URLs
   - Some websites block automated scraping

5. **Port already in use**
   - Change the port: `uvicorn app.main:app --reload --port 8001`
