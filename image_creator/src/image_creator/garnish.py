from __future__ import annotations

import re

from image_creator.models import Cocktail

GARNISH_FALLBACK = "no garnish visible"

METHOD_GARNISH_PATTERN = re.compile(
    r"garnish(?:ed)?(?:\s+with)?\s+([^.;]+)", re.IGNORECASE
)

GARNISH_WORDS = (
    "garnish",
    "zest",
    "twist",
    "slice",
    "wedge",
    "peel",
    "cherry",
    "olive",
    "mint",
    "sprig",
    "orange",
    "lemon",
    "lime",
    "celery",
    "cucumber",
    "pineapple",
)


def _normalize_phrase(text: str) -> str:
    phrase = text.strip(" .,:;-")
    phrase = re.sub(r"\s+", " ", phrase)
    return phrase.lower()


def _extract_from_method(method: str | None) -> str | None:
    if not method:
        return None
    match = METHOD_GARNISH_PATTERN.search(method)
    if not match:
        return None
    phrase = _normalize_phrase(match.group(1))
    return phrase or None


def _extract_from_ingredients(cocktail: Cocktail) -> str | None:
    for ingredient in cocktail.ingredients:
        candidates = [ingredient.name]
        if ingredient.raw:
            candidates.append(ingredient.raw)

        for candidate in candidates:
            lowered = candidate.lower()
            if any(word in lowered for word in GARNISH_WORDS):
                return _normalize_phrase(candidate)
    return None


def extract_garnish(cocktail: Cocktail) -> str:
    from_method = _extract_from_method(cocktail.method)
    if from_method:
        return from_method

    from_ingredients = _extract_from_ingredients(cocktail)
    if from_ingredients:
        return from_ingredients

    return GARNISH_FALLBACK
