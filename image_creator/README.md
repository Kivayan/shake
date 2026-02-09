# Cocktail Image Creator

Python CLI for generating cocktail images from `../src/data/cocktails.json` using LiteLLM and OpenRouter.

## Setup

```bash
cd image_creator
uv sync
cp .env.example .env
```

Set `OPENROUTER_API_KEY` in `.env`.

## Commands

```bash
uv run cocktail-images --help
uv run cocktail-images list
uv run cocktail-images models

uv run cocktail-images id margarita \
  --model google/gemini-2.5-flash-image \
  --dry-run

uv run cocktail-images select \
  --ids margarita,negroni \
  --model openai/gpt-5-image-mini

uv run cocktail-images all \
  --model sourceful/riverflow-v2-fast \
  --yes
```

## Supported Models

The CLI uses LiteLLM Router and accepts these friendly model names:

- `google/gemini-3-pro-image-preview`
- `google/gemini-2.5-flash-image`
- `bytedance-seed/seedream-4.5`
- `openai/gpt-5-image-mini`
- `openai/gpt-5-image`
- `sourceful/riverflow-v2-fast`
- `sourceful/riverflow-v2-pro`

Each friendly name is routed to its OpenRouter deployment (`openrouter/<friendly-name>`), and unsupported request params are dropped automatically to keep payloads compatible across the full list.

## Prompt Composition

Each prompt is:

1. Global prompt from `--global-prompt` or `--global-prompt-file`
2. Cocktail details (`name`, `glass`, extracted `garnish`)
3. Constraints prompt from `--constraints` or `--constraints-file`

Defaults at project root:

- `DEFAULT_GLOBAL_PROMPT.md`
- `DEFAULT_CONSTRAINTS.md`

Example override:

```bash
uv run cocktail-images id margarita \
  --model google/gemini-2.5-flash-image \
  --global-prompt-file ./DEFAULT_GLOBAL_PROMPT.md \
  --constraints-file ./DEFAULT_CONSTRAINTS.md
```

`--dry-run` prints rendered prompts and writes a manifest with `skipped` records.

## Output Layout

```text
output/
  <sanitized-model>/
    <timestamp>/
      <cocktail-id>.png
      manifest.json
```

`manifest.json` includes run metadata, options, per-item status, errors, and aggregate counts.
