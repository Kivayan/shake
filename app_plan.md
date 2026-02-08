```markdown
---
title: "Static IBA Cocktails Browser (Astro + Svelte)"
depth: "standard"
scope_type: "implementation-ready"
redaction: "not_needed"
source: "conversation transcript"
---

# 1) Snapshot (read this first)

- **Outcome:** Build a very small, read-only web page that lists IBA cocktails using static JSON data and client-side search, with no backend.
- **Purpose:** Provide a simple, fast, low-maintenance browser for IBA cocktail recipes.
- **Success:** Users can search cocktails (by name and ingredient) instantly in the browser; the site deploys as static files with zero server/runtime dependencies.
- **Current stage:** Decision.

# 2) Context & motivation (why this came up)

- **Starting point:** Desire to build a searchable IBA cocktails browser and question whether Astro + Svelte is appropriate, and whether a backend (FastAPI + DB) is needed.
- **Key constraints:** Keep it simple; avoid unnecessary infrastructure; dataset is small and largely static.
- **How the final direction emerged:** Exploration showed that the use case is read-only and search-heavy with a small dataset. Client-side search over static JSON fully satisfies requirements, making a backend unnecessary.

# 3) Final agreements

- Use **Astro** for page composition and build-time rendering.
- Use **Svelte components (islands)** only for client-side search/filtering.
- Use **Bun** for local development and build tooling.
- Store cocktail data as **static JSON** in the repository.
- **No backend**, **no database**, **no persistence**.
- **No favorites**, auth, or user state.
- Keep the data model minimal and extensible.

# 4) Decisions & rationale (decision log)

- **Decision:** No backend; static JSON + client-side search.
  - **Rationale:** Dataset is small; requirements are read-only; client-side search is sufficient and simpler.
  - **Alternatives considered:** FastAPI + SQLite/Postgres; Astro SSR with DB.
  - **Why not:** Adds infrastructure and maintenance with no clear benefit for current scope.
  - **Implications / follow-ups:** Deployment can be fully static; future backend can be added later if requirements expand.

- **Decision:** Astro + Svelte.
  - **Rationale:** Astro excels at static sites; Svelte provides lightweight interactivity for search.
  - **Alternatives considered:** Full SPA frameworks; heavier search tooling.
  - **Why not:** Overkill for the problem size.
  - **Implications / follow-ups:** Keep Svelte usage minimal (search/filter only).

- **Decision:** Minimal data model.
  - **Rationale:** Avoid premature modeling; easy to extend later.
  - **Alternatives considered:** Rich schema with measurements, methods, metadata.
  - **Why not:** Unnecessary complexity for the agreed scope.
  - **Implications / follow-ups:** Validate IDs and keep schema consistent.

# 5) Scope boundaries

## In scope

- Static list of IBA cocktails
- Text search (name + ingredients)
- Optional simple filters (e.g., category)
- Static deployment

## Out of scope / explicitly not doing

- Backend services (FastAPI, APIs)
- Database
- Favorites, notes, ratings
- Authentication or user accounts
- Advanced search (fuzzy engines, SSR search)

# 6) Open questions / TBDs

- **TBD:** Final source and licensing confirmation for IBA cocktail data.
  - **What’s needed to resolve:** Confirm a legally reusable source or curate data manually.

# 7) Next steps (proportionate)

1. Curate and validate `cocktails.json` (IDs, categories, ingredients).
2. Scaffold minimal Astro project.
3. Implement Svelte component for in-memory search/filter.
4. Deploy to a static host.
5. STOP if data licensing is unclear; resolve TBD before public deployment.
```
