
import os
from pathlib import Path

from dotenv import load_dotenv
from sarvamai import SarvamAI

# Load the API key from the project .env file
PROJECT_ROOT = Path(__file__).resolve().parent
load_dotenv(PROJECT_ROOT / ".env")

api_key = os.getenv("SARVAM_API_KEY")

if not api_key:
    raise RuntimeError("SARVAM_API_KEY not found in .env")

# Initialize Sarvam
client = SarvamAI(api_subscription_key=api_key)

# First translation request: English to Tamil
response = client.text.translate(
    input="Hello, how are you?",
    source_language_code="en-IN",
    target_language_code="ta-IN",
    model="sarvam-translate:v1"
)

print("\nSarvam API test successful!")
print("English: Hello, how are you?")
print("Tamil:", response.translated_text)
