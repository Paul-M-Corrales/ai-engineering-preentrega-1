import os
from dotenv import load_dotenv


load_dotenv()

LLM_PROVIDER = os.getenv(
    "LLM_PROVIDER", "anthropic"
).strip().lower()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "")

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "")