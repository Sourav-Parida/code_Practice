import os
from dotenv import load_dotenv

load_dotenv()


def get_settings():
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key or api_key == "your_api_key_here":
        raise ValueError("Set GOOGLE_API_KEY in your .env file or environment.")
    return {"model": os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"), "api_key": api_key}
