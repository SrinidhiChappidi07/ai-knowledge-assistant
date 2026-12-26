"""Settings. Topics: variables, data types, dictionaries, tuples."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
KNOWLEDGE_DIR = BASE_DIR / "knowledge_base"
HISTORY_FILE = BASE_DIR / "data" / "history.json"

SUPPORTED_MODELS = ("demo-model", "demo-model-detailed")   # tuple: fixed options
SUPPORTED_FORMATS = (".txt", ".csv", ".pdf")


def load_config() -> dict:
    """Build the configuration; environment variables can override defaults."""
    model = os.getenv("ASSISTANT_MODEL", SUPPORTED_MODELS[0])
    if model not in SUPPORTED_MODELS:
        print(f"Unsupported model '{model}'. Using {SUPPORTED_MODELS[0]}.")
        model = SUPPORTED_MODELS[0]
    return {
        "app_name": "AI Knowledge Assistant",            # str
        "model_name": model,
        "temperature": 0.7,                              # float (unused without an LLM)
        "max_tokens": 150,                               # int
        "user_name": os.getenv("ASSISTANT_USER", "Student"),
        "memory_enabled": True,                          # bool
        "cost_per_1000_tokens": 0.002,                   # illustrative rate only
    }
