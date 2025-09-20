import os
from dotenv import load_dotenv
load_dotenv()

OPENAI_API_KEY  = os.getenv("OPENAI_API_KEY")
print(f"DEBUG: OPENAI_API_KEY is loaded: {bool(OPENAI_API_KEY)}")