# AGENTS.md

Guidance for AI agents and new contributors working in this repository.

## What this repo is

This is a university course repository for **AI4SE** (AI for Software Engineering), 2026. It is **not** a single shippable product: it is a collection of weekly lab assignments (`Week_03` through `Week_08`) mixing source code, assignment briefs, reports, screenshots, and generated artifacts.

Primary language is **Python 3.12**. There is also Markdown (briefs/reports/ADRs), JSON (code-chunk artifacts), CSV/TXT (data corpora), and Jupyter notebooks.

## Layout

| Path | Role |
| --- | --- |
| `Week_03_Prompting/` | Prompt-engineering tasks (Task_1–Task_4), datasets, prediction CSVs, logs, notebooks. |
| `Week_04_Requirements/` | Requirements-engineering lab: `script.py` (LangGraph pipeline) extracting/deduplicating/prioritizing requirements from an email corpus in `data/corpus/`. |
| `Week_05_Designing/` | Design labs: ADRs (`ADR-001-modular-monolith.md`, `ADR-001-rentyourexpert-architecture.md`), `SKILL.md`, reports, product specs in `data/*.txt`. |
| `Week_06_Implementation/` | Main code deliverable. |
| `Week_08_Dissecting/` | "Dissect your coding assistant" assignment: briefs, task folders, screenshots. |
| `LICENSE` | MIT (Neltharion59, 2026). |
| `.idea/` | PyCharm project config; interpreter is the Miniconda env `ai4se`. |

### Main code (`Week_06_Implementation/Assignments/`)

- `implementation/playground/playground/` — the Python domain package (the most significant source):
  `base.py`, `models.py`, `inventory.py`, `orders.py`, `pricing.py`, `simulation.py`, `events.py`, `exceptions.py`, `enums.py`, `decorators.py`, `util.py`, `repository.py`, `__init__.py`.
- `implementation/playground/tests/test_*.py` — `unittest`-based tests.
- `pipeline.py` — CLI ETL pipeline (`chunk` / `embed` / `run`); see `usage.txt`.
- `Task_1/playground/` — a cloned copy of `https://github.com/Neltharion59/AI4SE_Playground`.

Generated artifacts that should not be edited by hand: `chunks/*.json`, `__pycache__/`, `.pytest_cache/`.

## Commands

There is **no** root `README.md`, `pyproject.toml`, `setup.py`, `requirements.txt`, `Makefile`, or CI config. Commands are inferred from inline docs and code.

**Playground tests** — run from the directory that contains both `playground/` and `tests/` (relative imports like `from playground.base import ...`):

```
python -m unittest discover -s tests
# or
pytest
```

**Pipeline** (`Week_06_Implementation/Assignments/pipeline.py`):

```
python pipeline.py chunk                      # Task 2 -> Task_2/chunks/
python pipeline.py embed                      # embed + index, prints count
python pipeline.py run --dry-run --limit 2    # generate bodies, write nothing
python pipeline.py run                        # full pipeline into implementation/
python pipeline.py run --skip-chunk           # reuse existing pickles
```

**Week 04 requirements pipeline** (`Week_04_Requirements/.../script.py`):

```
python script.py <input_dir>
```

Requires `langchain_openai`, `langgraph`, `pydantic`, `python-dotenv`, `IPython`, and OpenAI API keys loaded from `.env` (gitignored). No example `.env` is provided.

**Linting:** none configured. `.gitignore` mentions `.ruff_cache/` and mypy caches, but no `.ruff.toml`/`.flake8`/mypy config exists.

## Code conventions

Follow these when adding or changing Python code:

- Start every module with `from __future__ import annotations`.
- Docstring every public class and method. The existing style is a short summary plus Sphinx/RST fields (`:param:`, `:return:`, `:class:`, `:meth:`), and a `Raises:` section for validation errors.
- Use type hints throughout (`Mapping`, `Sequence`, `Iterator`, `TypedDict`, `Literal`, `Annotated`, …). Use `TYPE_CHECKING` guards to avoid circular imports (see `base.py`).
- Naming: `snake_case` functions/variables, `PascalCase` classes, `UPPER_CASE` enum members/constants, leading underscore for private attributes (`_cents`, `_sku`).
- Constructors validate input with `isinstance` and raise `TypeError` / `ValueError`. Prefer immutable value objects (e.g. `Money`) and read-only properties.
- `__init__.py` defines `__version__`, `__all__`, and re-exports the public API. Keep the public surface in sync when adding modules.
- Tests use `unittest.TestCase`, files named `test_<module>.py`, private helper classes prefixed with `_`, and `# noqa` / `# type: ignore[...]` only where intentional.

## Gotchas

- `orders.py` line ~106: `__len__` returns `len(self._lines)`, but the attribute is `self._items` — this would raise `AttributeError` if called. Be aware before touching `Order`.
- `Week_06_Implementation/Assignments/Task_1/playground/` is a cloned upstream repo; prefer `implementation/playground/` for real work.
- The repo mixes deliverables (reports, screenshots, JSON chunks) with source — do not assume a clean library layout.
- `Week_08_Dissecting/Assignments/Task_3/AGENTS.md` is scoped only to that folder; it describes expected deliverables (`.opencode/`, skills, MCP server) that are not present in this repo.
- Root `activate` is unreadable/leftover and not needed for documented workflows.
- No secrets are committed; `.env` is gitignored.
