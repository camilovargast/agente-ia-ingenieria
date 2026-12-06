# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

UC3M master's project (Proyecto 6, Grupo 6-35-58): a systems-engineering assistant that ingests sources (PDF/TXT/MD/DOCX) into a persistent per-project context, generates lifecycle artifacts (needs → requirements → architecture/design in SysML v2 → verification/validation in Gherkin), requires human approval, validates them and exports a traceability matrix. Everything user-facing (UI, error messages, CLI help, docs, commit messages) is written in **Spanish**; keep it that way.

## Commands

All tooling goes through `uv` (pinned lockfile; always use `--locked`/`--no-sync` as the scripts do).

```sh
./arrancar                       # sync runtime deps and serve the web UI at :8000 (seeds the "invernadero" demo)
./arrancar --sin-demo            # serve without seeding; PORT=8080 ./arrancar for another port
./pipeline                       # full CI gate: ruff, format check, pytest + coverage ≥80%, docs check,
                                 # radon, node --check app.js, OpenSpec validate, build wheel, smoke test
./pipeline --servir              # same, then serve the built wheel

uv run --locked pytest                                   # all tests
uv run --locked pytest tests/test_validation.py::test_x  # single test
uv run --locked ruff check ingenieria scripts tests
uv run --locked ruff format ingenieria scripts tests
uv run --locked python scripts/generar_docs.py           # regenerate derived docs (see below)
uv run --locked ingenieria --help   # servir, demo, proyectos, crear, consultar, cargar, artefacto, editar,
                                    # decidir, enlazar, generar, revisar, exportar, validar, indicadores
./entrega GRUPO_6-35-58          # build dist/<group>.tgz; refuses to run with a dirty tree
```

OpenSpec validation in `./pipeline` needs Node 22+ and npm. Copilot generation needs `COPILOT_GITHUB_TOKEN` (and optionally `COPILOT_MODEL`); `scripts/uv-local.sh` adds the `copilot` extra automatically when the token is set.

## Architecture

Package `ingenieria/` is a FastAPI app plus an argparse CLI sharing the same core modules:

- `domain.py` — Pydantic input models and the core vocabulary: artifact kinds (`Necesidad`/`Requisito`/`Arquitectura`/`Prueba` → IDs `NEC-/REQ-/ARQ-/PRU-NNN`), allowed categories per kind, statuses (`Propuesto`/`Aprobado`/`Rechazado`), generation phases, and the only legal link directions (`LINKS`). `Problem(message, status)` is the single error type; the API maps it to JSON with that HTTP status.
- `store.py` — no database. Each project is `$INGENIERIA_DATA/<id>/context.json` (default `data/`), a single JSON snapshot holding `sources`, `artifacts`, `links`, `reviews`. Mutations must go through `with store.write(pid) as context:` which takes an `fcntl` lock, bumps `revision` and saves atomically.
- `artifacts.py` — pure functions over the context dict: add, edit (archives history and marks linked artifacts `pending` for impact review), decide, link.
- `sources.py` — ingestion with provenance and hash; duplicate uploads are rejected.
- `assistant.py` — generation per phase. `STAGES` defines which approved artifacts of the previous phase feed each phase. Two providers: `demo` (offline deterministic templates, no credentials) and `copilot` (GitHub Copilot SDK, imported lazily as `copilot`, tools disabled, JSON schema–constrained output). All proposals land as `Propuesto` and need a human decision.
- `validation.py` — INCOSE-style rules, SHACL over an RDF view of the context (`standards/context.ttl`), SysML v2 (`sysmlpy`) and Gherkin syntax checks, duplicates and contradiction detection.
- `trace.py` — traceability matrix/coverage indicators computed from **approved** artifacts only, and Markdown/CSV/ZIP export.
- `demo.py` — seeds the fictional "Invernadero UC3M" project (id `invernadero`). The defense demo relies on it: approving `ARQ-004` and `PRU-004` moves complete-chain coverage from 75 % to 100 %; tests assert this, so keep the seed consistent.
- `static/` — vanilla JS single-page UI (no build step).

Tests (`tests/conftest.py`) use a `Store` on `tmp_path`, a `TestClient(create_app(store))`, and the `demo` fixture for the seeded project.

## Requirements traceability (derived files)

`docs/requisitos_v2.csv` (pipe-delimited, exactly 38 rows) is the single source of truth for requirements. Each row names its component file, ADR (`docs/adr-NN.md`) and verifying test function names. `scripts/generar_docs.py` asserts all of those exist and generates `openspec/specs/*/spec.md` and `docs/trazabilidad.md`; `--check` (run in `./pipeline`) fails if they are stale. Therefore:

- Never hand-edit `openspec/specs/*/spec.md` or `docs/trazabilidad.md`; edit the CSV and regenerate.
- Renaming/removing a test, component file or ADR referenced in the CSV breaks the docs generation — update the CSV too.

## Workflow

`main` is the deliverable, `develop` integrates; work on `feature/p6-XX-descripcion` or `fix/p6-XX-descripcion` branched from `develop`. PRs link the issue, requirement ID and test/ADR. CI (`.github/workflows/ci.yml`) runs `./pipeline`, a Docker Compose smoke test and `./entrega`.

`.hermes/skills/ingenieria-ciclo/SKILL.md` plus `scripts/hermes-puente` expose a read/generate subset of the CLI to Hermes Agent; keep the bridge's allowed operations in sync with CLI command names.
