import os
from dotenv import load_dotenv
load_dotenv()

OPENAI_API_KEY  = os.getenv("OPENAI_API_KEY")
print(f"DEBUG: OPENAI_API_KEY is loaded______>: {bool(OPENAI_API_KEY)}")
print("OPENAI_API_KEY:", repr(OPENAI_API_KEY))