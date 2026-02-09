from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, TypeAdapter


class CocktailImage(BaseModel):
    model_config = ConfigDict(extra="forbid")

    src: str | None
    alt: str | None


class CocktailIngredient(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    amountMl: float | int | None
    note: str | None
    raw: str | None


class Cocktail(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    name: str
    category: str | None
    type: str | None
    served: str | None
    glass: str | None
    method: str | None
    notes: str | None
    image: CocktailImage
    ingredients: list[CocktailIngredient]


class RunItemRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    name: str
    glass: str
    garnish: str
    prompt: str
    status: Literal["success", "failed", "skipped"]
    output_file: str | None
    error: str | None
    duration_ms: int


class RunCounts(BaseModel):
    model_config = ConfigDict(extra="forbid")

    success: int
    failed: int
    skipped: int


class RunManifest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    timestamp: str
    model: str | None
    mode: str
    options: dict[str, str | int | bool | None]
    source_data_path: str
    interrupted: bool = False
    items: list[RunItemRecord]
    counts: RunCounts


cocktail_list_adapter = TypeAdapter(list[Cocktail])
