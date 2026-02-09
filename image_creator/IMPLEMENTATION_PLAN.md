# Cocktail Image Creator - Implementation Plan

## Goal

Build a fully isolated Python CLI tool in `image_creator/` that generates cocktail images from `src/data/cocktails.json` using LiteLLM with OpenRouter models.

The tool must:

- Compose prompts as `global_prompt + cocktail(name, glass, garnish)`.
- Support generation modes: `all`, `id`, `select`.
- Show clear console status/progress.
- Save outputs to `image_creator/output/<sanitized-model>/<timestamp>/<cocktail-id>.png`.
- Save a run manifest with per-item status and errors.

No code, config, venv, or runtime artifacts should live outside `image_creator/`.

## Scope and Constraints

- Package/dependency manager: `uv`
- Python runtime: project-local `.venv` managed by `uv`
- LLM abstraction: `litellm`
- Provider: OpenRouter (`OPENROUTER_API_KEY`)
- Retry handling: use LiteLLM-native retry options only (no `tenacity`)
- Data source default: `../src/data/cocktails.json` (relative to `image_creator/`)

## File and Module Layout

```text
image_creator/
  pyproject.toml
  uv.lock
  .env.example
  .gitignore
  README.md
  IMPLEMENTATION_PLAN.md
  src/
    image_creator/
      __init__.py
      cli.py
      config.py
      models.py
      data_loader.py
      garnish.py
      prompting.py
      generator.py
      io.py
      progress.py
  output/              # runtime artifacts
  logs/                # runtime artifacts (optional)
```

## Dependency Set

Runtime dependencies:

- `litellm`
- `pydantic`
- `python-dotenv`
- `rich`
- `httpx`

Optional dev dependency:

- `ruff`

## CLI Contract

Entrypoint command:

- `uv run cocktail-images ...`

Subcommands:

- `all`
- `id <cocktail_id>`
- `select --ids <id1,id2,...>`
- `list` (recommended utility)

Common options:

- `--model <openrouter-model>` (required for generation)
- `--global-prompt "..."`
- `--global-prompt-file <path>`
- `--size <WxH>` (default `1024x1024`)
- `--quality <value>` (default `high`)
- `--response-format <value>` (default `b64_json`)
- `--concurrency <int>` (default `2`)
- `--timeout <seconds>` (default `90`)
- `--num-retries <int>` (default `2`)
- `--output-dir <path>` (default `image_creator/output`)
- `--data-file <path>` (default `../src/data/cocktails.json`)
- `--dry-run`
- `--yes` (skip safety confirmation for `all`)

## Prompting Contract

Prompt is composed in two layers:

1. Global style prompt (environment, photography style, lighting, camera consistency)
2. Dynamic cocktail details:
   - cocktail name
   - glass type
   - garnish

Garnish extraction heuristic order:

1. Parse `method` for patterns around `garnish`.
2. Parse `ingredients[].name` and `ingredients[].raw` for garnish-like phrases.
3. Fallback to `"no garnish visible"`.

The final prompt should force consistency:

- single cocktail in frame
- realistic drink photography
- no labels/text/watermarks
- focus on drink and garnish

## Runtime Behavior

1. Load env and validate `OPENROUTER_API_KEY`.
2. Load and validate cocktail dataset.
3. Resolve target cocktails by selected mode.
4. Build run directory using model + timestamp.
5. For each cocktail:
   - build prompt
   - call `litellm.image_generation(...)`
   - decode `b64_json` or download `url`
   - save image as `<cocktail-id>.png`
   - collect status/result
6. Write final manifest (`manifest.json`) and print summary.

## Manifest Schema (minimum)

`manifest.json` should include:

- run metadata: timestamp, model, CLI options, source data path
- per-item records:
  - `id`
  - `name`
  - `glass`
  - `garnish`
  - `prompt`
  - `status` (`success|failed|skipped`)
  - `output_file`
  - `error`
  - `duration_ms`
- aggregate counts: success/failed/skipped

## Error Handling Rules

- Fail-fast for missing API key, invalid model arg, malformed dataset, or empty selection.
- Isolate per-item failures so batch continues.
- Use LiteLLM-native retries (`num_retries`) and timeout values.
- Support both image payload styles:
  - base64 data via `b64_json`
  - URL download fallback
- Handle Ctrl+C gracefully: stop new work, write partial manifest.

## Exact Build Tasks

### Phase 1 - Scaffold and project setup

1. Create package skeleton and source module tree under `image_creator/src/image_creator`.
2. Create `pyproject.toml` with:
   - package metadata
   - dependencies
   - console script `cocktail-images=image_creator.cli:app` (or main)
3. Run `uv sync` to create `uv.lock` and local environment.
4. Create `.env.example` with `OPENROUTER_API_KEY=`.
5. Create `.gitignore` in `image_creator/` for `.venv`, `output`, `logs`, `__pycache__`, `.env`.

Deliverable: Tool installs and `uv run cocktail-images --help` works.

### Phase 2 - Data contracts and loading

1. Add Pydantic models for cocktail schema and run-record schema in `models.py`.
2. Implement JSON loader in `data_loader.py` with strict validation.
3. Implement selectors:
   - all cocktails
   - single by id
   - multiple by ids
4. Add `list` command support to print valid IDs and names.

Deliverable: CLI can list and resolve target cocktail objects reliably.

### Phase 3 - Prompting and garnish extraction

1. Implement garnish extraction in `garnish.py`.
2. Implement prompt builder in `prompting.py`:
   - global prompt input
   - dynamic details from cocktail
   - consistency constraints
3. Add `--dry-run` output to show rendered prompts without generation.

Deliverable: Prompt text is deterministic and inspectable.

### Phase 4 - Image generation integration

1. Implement `generator.py` wrapper for `litellm.image_generation`.
2. Pass through supported request params (`model`, `size`, `quality`, `timeout`, `num_retries`, optional `n=1`).
3. Parse response for `b64_json` first, then URL fallback.
4. Normalize exceptions into concise error messages for manifest/logging.

Deliverable: One prompt can produce one image bytes payload consistently.

### Phase 5 - Output and manifest

1. Implement output path builder and model sanitization in `io.py`.
2. Create run directory: `output/<sanitized-model>/<timestamp>/`.
3. Save image bytes as `<id>.png`.
4. Write `manifest.json` at run root.

Deliverable: Generated files and metadata are reproducible and auditable.

### Phase 6 - CLI wiring and progress UX

1. Wire subcommands and options in `cli.py`.
2. Implement progress display in `progress.py` using `rich`.
3. Add safety confirmation for `all` unless `--yes` is set.
4. Print final summary table and manifest path.

Deliverable: End-to-end runs with clear progress and final status output.

### Phase 7 - Documentation and smoke checks

1. Write `README.md`:
   - setup
   - env config
   - command examples for `id`, `select`, `all`, `dry-run`
   - output tree and manifest explanation
2. Execute smoke checks:
   - `uv run cocktail-images list`
   - `uv run cocktail-images id margarita --model <model> --dry-run`
   - one real generation run for a single id (with valid API key)

Deliverable: New contributor can run the tool with no additional context.

## Suggested Command Sequence

```bash
cd image_creator
uv sync
uv run cocktail-images --help
uv run cocktail-images list
uv run cocktail-images id margarita --model openrouter/google/gemini-2.5-flash-image --dry-run
uv run cocktail-images id margarita --model openrouter/google/gemini-2.5-flash-image
```

## Acceptance Criteria

- `id` mode writes one image named exactly `<cocktail-id>.png`.
- `select` mode writes one image per selected id.
- `all` mode works and is guarded by confirmation (or `--yes`).
- Console shows request status and progress.
- `manifest.json` contains all run and per-image status details.
- Entire utility stack remains confined to `image_creator/`.
