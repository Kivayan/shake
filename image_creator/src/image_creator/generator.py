from __future__ import annotations

import base64
import re
from dataclasses import dataclass
from functools import lru_cache

import httpx
from litellm import Router

MODEL_REGISTRY: dict[str, str] = {
    "google/gemini-3-pro-image-preview": "google/gemini-3-pro-image-preview",
    "google/gemini-2.5-flash-image": "google/gemini-2.5-flash-image",
    "bytedance-seed/seedream-4.5": "bytedance-seed/seedream-4.5",
    "openai/gpt-5-image-mini": "openai/gpt-5-image-mini",
    "openai/gpt-5-image": "openai/gpt-5-image",
    "sourceful/riverflow-v2-fast": "sourceful/riverflow-v2-fast",
    "sourceful/riverflow-v2-pro": "sourceful/riverflow-v2-pro",
}

OPENROUTER_PREFIX = "openrouter/"


@dataclass
class GeneratedImage:
    image_bytes: bytes
    source: str


def list_supported_models() -> list[tuple[str, str]]:
    return [(friendly, f"{OPENROUTER_PREFIX}{provider}") for friendly, provider in MODEL_REGISTRY.items()]


def resolve_model_name(model: str) -> str:
    candidate = model.strip()
    if candidate in MODEL_REGISTRY:
        return candidate

    if candidate.startswith(OPENROUTER_PREFIX):
        without_prefix = candidate[len(OPENROUTER_PREFIX) :]
        if without_prefix in MODEL_REGISTRY:
            return without_prefix

    supported = ", ".join(MODEL_REGISTRY.keys())
    raise ValueError(f"Unsupported --model '{model}'. Supported values: {supported}")


@lru_cache(maxsize=2)
def _build_router(api_key: str) -> Router:
    model_list = [
        {
            "model_name": friendly,
            "litellm_params": {
                "model": f"{OPENROUTER_PREFIX}{provider}",
                "api_key": api_key,
                "drop_params": True,
            },
        }
        for friendly, provider in MODEL_REGISTRY.items()
    ]
    return Router(model_list=model_list)


def normalize_error(exc: Exception) -> str:
    message = str(exc).strip()
    if not message:
        return exc.__class__.__name__
    return message


def _read_field(item: object, key: str) -> object:
    if isinstance(item, dict):
        return item.get(key)
    return getattr(item, key, None)


def _extract_unsupported_param(message: str) -> str | None:
    match = re.search(r"Setting `([^`]+)` is not supported", message)
    if not match:
        return None
    return match.group(1)


def _is_4k_rejection(message: str) -> bool:
    lowered = message.lower()
    return "4k image output is not supported" in lowered


def generate_image(
    *,
    model: str,
    api_key: str,
    prompt: str,
    size: str,
    quality: str,
    response_format: str,
    timeout: int,
    num_retries: int,
) -> GeneratedImage:
    router = _build_router(api_key)
    resolved_model = resolve_model_name(model)

    request_params: dict[str, object] = {
        "size": size,
        "quality": quality,
        "response_format": response_format,
        "timeout": timeout,
        "num_retries": num_retries,
        "n": 1,
    }

    if resolved_model.startswith("sourceful/"):
        request_params.pop("quality", None)

    while True:
        try:
            response = router.image_generation(prompt=prompt, model=resolved_model, **request_params)
            break
        except Exception as exc:  # noqa: BLE001
            error_message = str(exc)
            unsupported_param = _extract_unsupported_param(error_message)
            if unsupported_param and unsupported_param in request_params:
                request_params.pop(unsupported_param, None)
                continue
            if _is_4k_rejection(error_message) and "quality" in request_params:
                request_params.pop("quality", None)
                continue
            raise

    data = _read_field(response, "data")
    if not data or not isinstance(data, list):
        raise RuntimeError("Image response did not contain data entries.")

    item = data[0]
    b64_json = _read_field(item, "b64_json")
    if isinstance(b64_json, str) and b64_json:
        return GeneratedImage(
            image_bytes=base64.b64decode(b64_json, validate=True),
            source="b64_json",
        )

    url = _read_field(item, "url")
    if isinstance(url, str) and url:
        http_response = httpx.get(url, timeout=timeout)
        http_response.raise_for_status()
        return GeneratedImage(image_bytes=http_response.content, source="url")

    raise RuntimeError("Image response contained neither b64_json nor url.")
