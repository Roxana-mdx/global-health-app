# Lab 3 prompt log

## Entry 1: refactor of the import scripts

- **Tool and model:** Claude (claude.ai), model: Sonnet 5.5
- **Date:** 2026-11-13
- **Prompt:** I attached the Lab 3 PDF and asked to start Phase 3, working step by step in the lab's order. I asked Claude to refactor `etl/import_worldbank.py` and `etl/import_ihme.py` so each exposes an `import_all()` that returns results instead of printing and exiting.
- **Result (files and commit):** `etl/step_result.py`, `etl/import_runner.py`, `etl/import_worldbank.py`, `etl/import_ihme.py`. Commit: `9dded3d` "Lab 3: import scripts return results through import_all()".
- **Your changes:** I re-ran both imports and compared the row counts in pgAdmin (same numbers as before).

## Entry 2: domain types, repository and service

- **Tool and model:** Claude (claude.ai), model: Sonnet 5.5
- **Date:** 2026-11-13
- **Prompt:** I asked for the layered structure from the lab: plain types in `app/domain.py`, a repository with filters and stable paging, and services for observations and for the ETL actions.
- **Result (files and commit):** `app/domain.py`, `app/repositories/observation_repository.py`, `app/services/observation_service.py`, `app/services/etl_service.py`. Commits: `d513918` "Lab 3: domain types and observation repository", `d2326a2` services commit.
- **Your changes:** I ran the checks for the repository (the test with the 13 rows) and for the service, and reported the results. I compared the results with the data in pgAdmin.

## Entry 3: controllers, templates and dependency wiring

- **Tool and model:** Claude (claude.ai), model: Sonnet 5.5
- **Date:** 2026-11-18
- **Prompt:** I asked for the web layer: a GET page with filters in the query string, POST buttons for the extract and load actions, Jinja2 templates with inheritance, and wiring with FastAPI `Depends`.
- **Result (files and commit):** `app/controllers/`, `app/templates/`, `app/dependencies.py`, `app/main.py`. Commit: `60b4b45`.
- **Your changes:** I ran the app, produced the 3 screenshots for Task 3.1 and wrote the browser check in Task 3.2.

## Entry 4: tests for the repository, service and controller layers

- **Tool and model:** Claude (claude.ai), model: Sonnet 5.5
- **Date:** 2026-11-18
- **Prompt:** I asked for tests for each layer: service tests with a fake repository, repository tests on real PostgreSQL in a temporary schema, controller tests with `dependency_overrides`.
- **Result (files and commit):** `tests/`. Commit: `ce27fdc`. 54 tests passed.
- **Your changes:** I ran `python -m pytest`; replaced `httpx` with `httpx2` in `requirements.txt` after the deprecation warning.

## Entry 5: Task 3.3, the sex filter

- **Tool and model:** Claude (claude.ai), model: Sonnet 5.5
- **Date:** 2026-11-18
- **Prompt:** I asked to add a `sex` filter (BTSX / MLE / FMLE) through all layers, as in the lab.
- **Result (files and commit):** changes in `app/domain.py`, repository, service, controller, template and tests. Commit: `7d26eed` "Lab 3: sex filter through all layers".
- **Your changes:** I checked in the browser: country=ROU with MLE gives 0 rows, with FMLE gives 306 rows.

## Entry 6: Task 3.4, architecture test

- **Tool and model:** Claude (claude.ai), model: Sonnet 5.5
- **Date:** 2026-11-18
- **Prompt:** I asked for a test that fails when a lower layer imports from an upper layer.
- **Result (files and commit):** `tests/test_architecture.py` (uses the `ast` module). Commit: `21e979f` "Lab 3: architecture test for the dependency rule". 62 tests passed.
- **Your changes:** I added `from fastapi import Request` to `observation_service.py` on purpose to make the test fail (screenshot in `docs/img/`), then removed it.

