## AGENTS Playbook

This file is for coding agents working in this repository.
It captures commands, conventions, and guardrails discovered from the codebase.

## Project Overview

- App type: Astro static site + Python CLI sub-project.
- Package manager lockfiles present: `bun.lock` (root app), `image_creator/uv.lock` (Python CLI).
- Language mix: Astro, TypeScript, JavaScript (ESM), CSS, Python.
- Data source: `data/iba-cocktails-wiki.json`.
- Normalized app data: `src/data/cocktails.json`.
- Main pages: `src/pages/index.astro`, `src/pages/cocktails/[id].astro`.
- Additional sub-project: `image_creator/` (cocktail image generation CLI).

## Core Philosophy

- Follow direct user commands first.
- For time-sensitive or versioned facts, use `context7` to verify.
- Prefer the simplest working solution; skip premature optimization.
- Follow best practices and give a brief why.
- Avoid over-engineering.
- Keep code short; skip extra boilerplate unless asked.
- Respect existing code structure and style.
- Change only what is required for the request.
- Modify only where directed; avoid unsolicited cleanup.
- Integrate with existing logic; do not rewrite large sections unnecessarily.
- Do not suggest or implement tests unless asked.
- If requirements are ambiguous, ask for clarification.
- Keep README files up to date when relevant.
- Fail fast; do not add fallback paths unless requested.

## Install

- `bun install`
- `cd image_creator && uv sync`

## Dev / Build / Preview Commands

- `bun run dev` - start Astro dev server.
- `bun run build` - create production build.
- `bun run preview` - preview built output locally.
- `bun run check` - run `astro check` (type/content diagnostics).
- `bun run data:normalize` - regenerate `src/data/cocktails.json` from source data.
- `cd image_creator && uv run cocktail-images --help` - show image creator CLI commands.
- `cd image_creator && uv run cocktail-images list` - list available cocktail IDs.
- `cd image_creator && uv run cocktail-images id <cocktail-id> --model <model> [--dry-run]` - generate one cocktail image.
- `cd image_creator && uv run cocktail-images all --model <model> --yes` - generate images for full dataset.

## Lint / Format / Test Reality Check

- There is currently no dedicated lint script in `package.json`.
- There is currently no formatter script in `package.json`.
- There is currently no test runner configured in `package.json`.
- Use `bun run check` as the main static correctness gate.
- `image_creator/` has no configured test runner yet.
- `image_creator/` dev tooling includes Ruff via optional dependency (`uv run ruff check`).

## Running a Single Test

- Not available right now: no test framework is configured.
- If tests are added later (for example Vitest), the expected single-test pattern is:
- `bunx vitest path/to/file.test.ts`
- Name-filter pattern (if supported by chosen runner):
- `bunx vitest path/to/file.test.ts -t "test name"`
- Do not add test tooling unless the user explicitly asks.

## NPM Equivalents (if bun is unavailable)

- `npm run dev`
- `npm run build`
- `npm run preview`
- `npm run check`
- `npm run data:normalize`

## Repo Map

- `src/layouts/Layout.astro` - shared document shell and global font includes.
- `src/pages/index.astro` - listing/search/filter UI and client-side filtering script.
- `src/pages/cocktails/[id].astro` - static detail page per cocktail.
- `src/styles/global.css` - design tokens and base styles.
- `src/lib/types.ts` - core TypeScript interfaces for normalized cocktail data.
- `scripts/normalize-cocktails.mjs` - source-data normalization script.
- `image_creator/src/image_creator/cli.py` - Python CLI entrypoint (`cocktail-images`).
- `image_creator/src/image_creator/generator.py` - model invocation + image generation flow.
- `image_creator/src/image_creator/prompting.py` - prompt composition helpers.
- `image_creator/DEFAULT_GLOBAL_PROMPT.md` - default global creative prompt.
- `image_creator/DEFAULT_CONSTRAINTS.md` - default image constraints.

## Code Style: General

- Use ESM imports/exports.
- Use double quotes for strings.
- Keep semicolons.
- Prefer `const`; use `let` only when reassignment is required.
- Keep functions focused and small.
- Prefer straightforward loops/array methods over clever abstractions.
- Preserve current file organization and naming before introducing new patterns.

## Code Style: Imports

- Keep imports at the top of frontmatter/module scope.
- In Astro files, place imports inside the `---` frontmatter block.
- Use `import type` for type-only imports in TypeScript where applicable.
- Prefer relative imports that match existing conventions.
- Avoid unused imports.

## Code Style: TypeScript and Types

- Project extends `astro/tsconfigs/strict`; keep code type-safe.
- Reuse existing interfaces in `src/lib/types.ts` instead of redefining shapes.
- Favor explicit nullable unions (`string | null`) when data can be absent.
- Narrow DOM types with `instanceof` checks before usage.
- Avoid `any`; prefer precise types or inferred types from well-typed data.

## Code Style: Naming

- Types/interfaces: PascalCase (`Cocktail`, `CocktailIngredient`).
- Variables/functions: camelCase (`normalizeIngredient`, `categoryOptions`).
- Constants: UPPER_SNAKE_CASE for true constants in scripts (`INPUT_PATH`).
- File names for Astro routes follow route semantics (`[id].astro`).
- CSS class names currently use lowercase kebab-case (`have-tiles`, `detail-shell`).

## Code Style: Astro Patterns

- Put data loading/computation in frontmatter.
- Keep template markup declarative; compute complex values above template.
- Use `getStaticPaths()` for dynamic static routes.
- Keep client-side script blocks focused on UI behavior only.
- Guard DOM access in scripts before attaching listeners.

## Code Style: CSS Patterns

- Reuse CSS variables from `:root` in `src/styles/global.css`.
- Keep design token usage consistent (`--accent`, `--line`, `--shadow-*`).
- Follow existing responsive approach using `@media (max-width: ...)`.
- Prefer component-local styles in `.astro` files for page-specific UI.
- Keep global CSS for resets, tokens, typography, and shared shell rules.

## Error Handling and Data Rules

- Fail fast by default; do not add silent fallback behavior.
- In scripts, bubble failures to top-level `.catch` and set non-zero exit code.
- Preserve normalized data shape used by pages and types.
- Do not change generated JSON structure unless task explicitly requires it.

## Change Scope Rules for Agents

- Touch only files needed for the requested change.
- Do not refactor unrelated code.
- Do not rename/move files unless required.
- Keep edits minimal, readable, and style-consistent.
- Update docs when behavior or commands materially change.

## Cursor / Copilot Rules

- `.cursor/rules/`: not present.
- `.cursorrules`: not present.
- `.github/copilot-instructions.md`: not present.
- No additional Cursor/Copilot rule files were found at repository root paths.

## Agent Execution Notes

- Before finishing substantial edits, run `bun run check` when possible.
- Run `bun run build` when changes affect routing, Astro config, or production output.
- For `image_creator/` edits, run `uv run cocktail-images --help` (or a targeted command with `--dry-run`) to validate CLI wiring.
- If command execution is not possible, state what should be run manually.
- Prefer small diffs that are easy for humans to review.
