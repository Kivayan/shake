from __future__ import annotations

from image_creator.models import Cocktail

def build_prompt(
    cocktail: Cocktail,
    garnish: str,
    global_prompt: str,
    constraints_prompt: str,
) -> str:
    resolved_global = global_prompt.strip()
    resolved_constraints = constraints_prompt.strip()
    if not resolved_global:
        raise ValueError("Global prompt must not be empty.")
    if not resolved_constraints:
        raise ValueError("Constraints prompt must not be empty.")

    glass = cocktail.glass or "unspecified glass"
    return (
        f"{resolved_global}\n\n"
        f"Cocktail: {cocktail.name}\n"
        f"Glass: {glass}\n"
        f"Garnish: {garnish}\n\n"
        "Constraints:\n"
        f"{resolved_constraints}"
    )
