from __future__ import annotations

import json
from pathlib import Path

from image_creator.models import Cocktail, cocktail_list_adapter


def load_cocktails(data_file: Path) -> list[Cocktail]:
    if not data_file.exists():
        raise FileNotFoundError(f"Data file not found: {data_file}")

    payload = json.loads(data_file.read_text(encoding="utf-8"))
    cocktails = cocktail_list_adapter.validate_python(payload)
    if not cocktails:
        raise ValueError("Cocktail dataset is empty.")
    return cocktails


def select_all(cocktails: list[Cocktail]) -> list[Cocktail]:
    return cocktails


def select_by_id(cocktails: list[Cocktail], cocktail_id: str) -> list[Cocktail]:
    for cocktail in cocktails:
        if cocktail.id == cocktail_id:
            return [cocktail]
    raise ValueError(f"Unknown cocktail id: {cocktail_id}")


def select_by_ids(cocktails: list[Cocktail], ids: list[str]) -> list[Cocktail]:
    if not ids:
        raise ValueError("Selection is empty.")

    by_id = {cocktail.id: cocktail for cocktail in cocktails}
    ordered_unique_ids: list[str] = []
    seen: set[str] = set()
    for item_id in ids:
        if item_id not in seen:
            ordered_unique_ids.append(item_id)
            seen.add(item_id)

    missing = [item_id for item_id in ordered_unique_ids if item_id not in by_id]
    if missing:
        raise ValueError(f"Unknown cocktail id(s): {', '.join(missing)}")

    return [by_id[item_id] for item_id in ordered_unique_ids]
