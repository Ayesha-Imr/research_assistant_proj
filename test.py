import requests
import time

# Submit research query
response = requests.post(
    "http://127.0.0.1:8000/api/research",
    json={"query": "Latest developments in quantum computing"}
)

result = response.json()
print(f"Status: {result['status']}")
print(f"Message: {result['message']}")
print(f"Download URL: {result['download_url']}")

# Download the CSV file
download_url = result['download_url']
csv_response = requests.get(f"http://127.0.0.1:8000{download_url}")

with open("research_results.csv", "wb") as f:
    f.write(csv_response.content)

print("CSV file downloaded successfully!")