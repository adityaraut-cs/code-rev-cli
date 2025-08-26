import os
from dotenv import load_dotenv


load_dotenv()

# Backwards-compatible constants (evaluated at import-time)
# Prefer using the getters below to read fresh env at runtime.
AI_PROVIDER = os.getenv("AI_PROVIDER", "gemini").strip().lower()
MODEL_NAME = os.getenv("AI_MODEL", "gemini-1.5-pro")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")


def get_ai_provider() -> str:
    return os.getenv("AI_PROVIDER", "gemini").strip().lower()


def get_model_name() -> str:
    # Use the model explicitly provided in env, fallback to the import-time default
    return os.getenv("AI_MODEL", MODEL_NAME)


def get_google_api_key() -> str:
    return os.getenv("GOOGLE_API_KEY", "")


def get_anthropic_api_key() -> str:
    return os.getenv("ANTHROPIC_API_KEY", "")

