from google import genai
from config import GEMINI_API_KEY

client = genai.Client(api_key=GEMINI_API_KEY)

try:
    print("Fetching models...")
    models = client.models.list()
    for m in models:
        print(f"Found: {m.name}")
except Exception as e:
    print(f"Connection Failed: {e}")