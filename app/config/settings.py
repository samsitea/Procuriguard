import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file from the backend root directory
backend_root = Path(__file__).parent.parent.parent
env_path = backend_root / ".env"
if env_path.exists():
    load_dotenv(env_path)
else:
    # Fallback to current directory
    load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    print("Warning: GOOGLE_API_KEY not found in environment variables.")
    print("Please create a .env file in the backend root directory with:")
    print("GOOGLE_API_KEY=your_api_key_here")
