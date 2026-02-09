from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_DIR = Path(__file__).resolve().parents[2]
DEFAULT_DATA_FILE = Path("../src/data/cocktails.json")
DEFAULT_OUTPUT_DIR = PROJECT_DIR / "output"
DEFAULT_GLOBAL_PROMPT_FILE = PROJECT_DIR / "DEFAULT_GLOBAL_PROMPT.md"
DEFAULT_CONSTRAINTS_FILE = PROJECT_DIR / "DEFAULT_CONSTRAINTS.md"


def resolve_project_path(path_like: str | Path) -> Path:
    path = Path(path_like)
    if path.is_absolute():
        return path
    return (PROJECT_DIR / path).resolve()


def load_environment() -> str:
    load_dotenv(PROJECT_DIR / ".env")
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("Missing OPENROUTER_API_KEY. Set it in image_creator/.env.")
    return api_key
