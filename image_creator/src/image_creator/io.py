from __future__ import annotations

import re
from datetime import UTC, datetime
from pathlib import Path

from image_creator.models import RunManifest


def sanitize_model_name(model: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9._-]+", "-", model.strip())
    cleaned = cleaned.strip("-")
    return cleaned or "model"


def timestamp_utc() -> str:
    return datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")


def create_run_directory(output_dir: Path, model: str, timestamp: str) -> Path:
    run_dir = output_dir / sanitize_model_name(model) / timestamp
    run_dir.mkdir(parents=True, exist_ok=True)
    return run_dir


def save_image(run_dir: Path, cocktail_id: str, image_bytes: bytes) -> Path:
    output_file = run_dir / f"{cocktail_id}.png"
    output_file.write_bytes(image_bytes)
    return output_file


def write_manifest(run_dir: Path, manifest: RunManifest) -> Path:
    manifest_path = run_dir / "manifest.json"
    manifest_path.write_text(
        manifest.model_dump_json(indent=2),
        encoding="utf-8",
    )
    return manifest_path
