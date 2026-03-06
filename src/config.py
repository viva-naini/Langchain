"""Central configuration for ProspectGraph."""

import os
from dotenv import load_dotenv

load_dotenv()

LLM_MODEL_NAME = "claude-sonnet-4-20250514"

REQUIRED_ENV_VARS = [
    "TAVILY_API_KEY",
    "ANTHROPIC_API_KEY",
    "LANGCHAIN_API_KEY",
]


def validate_env() -> None:
    """Validate that all required environment variables are set. Call at app startup."""
    for var in REQUIRED_ENV_VARS:
        if not os.getenv(var):
            raise EnvironmentError(f"Missing required environment variable: {var}")
