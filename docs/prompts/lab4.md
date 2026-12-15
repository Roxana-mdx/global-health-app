# Lab 4 prompts

All the code of this lab was written by an AI assistant from the fragments and the description in the Lab 4 PDF. I did not write code myself; my own changes are listed under "Your changes" of each prompt. The repository of the teacher was not used as a source (only its GitHub front page was opened, to look for the task texts). Messages that were only the pasted output of a command are shown in square brackets.

## Prompt 1 – the Lab 4 PDF
- Tool and model: Claude (claude.ai), Claude Sonnet 5.5 (`claude-sonnet-5-5`)
- Date: 2026-12-01
- Prompt: [attached the Lab 4 PDF, without any text]
- Result: a reading of the lab and a plan in steps (lookup lists, averages per period, page shell, JavaScript modules, tests, documents). No code. The assistant also noted that the texts of Task 4.1, 4.2 and 4.4 are not in the PDF.
- Your changes: none.

## Prompt 2 – period averages in the domain, repository and service layers
- Tool and model: Claude (claude.ai), Claude Sonnet 5.5 (`claude-sonnet-5-5`)
- Date: 2026-12-02
- Prompt: [attached app/dependencies.py, app/domain.py and app/main.py] fac capturi de ecran peste tot ca sa fiu safe?
- Result: `app/domain.py` (new types `IndicatorInfo`, `PeriodAverageQuery`, `PeriodAverage`), `app/repositories/period_average_repository.py`, `app/services/period_average_service.py`, `app/dependencies.py`. Commit: `d8a5c0c` "Lab 4: period averages in the service and data access layers".
- Your changes: the old `domain.py` was still in place at first (`ImportError: cannot import name 'IndicatorInfo'`). I added the three classes to it and the import worked. I ran `python -m pytest` (64 passed: the architecture test now also checks the two new files).

## Prompt 3 – DTOs and the lookup lists
- Tool and model: Claude (claude.ai), Claude Sonnet 5.5 (`claude-sonnet-5-5`)
- Date: 2026-12-02
- Prompt: gata
- Result: `app/controllers/api/__init__.py`, `app/controllers/api/schemas.py`, `app/controllers/api/reference_data_api.py`, `app/main.py`, and new methods in `app/services/observation_service.py` and `app/repositories/observation_repository.py`; tests `tests/test_reference_data_api.py` and two in `tests/test_observation_repository.py`. Commit: `f93481c` "Lab 4: REST API for the lookup lists (backend)".
- Your changes: in `observation_controller.py` and `etl_controller.py` I changed the router to `include_in_schema=False` by hand, so that only the JSON routes appear in `/api/docs`. `python -m pytest`: 72 passed.

## Prompt 4 – the period-averages endpoint
- Tool and model: Claude (claude.ai), Claude Sonnet 5.5 (`claude-sonnet-5-5`)
- Date: 2026-12-02
- Prompt: [pasted the output of `python -m pytest`: 72 passed]
- Result: DTOs for the averages in `schemas.py`, `app/controllers/api/period_average_api.py`, `app/main.py`; tests `test_period_average_service.py`, `test_period_average_repository.py`, `test_period_average_api.py`. Commit: `eb60e0e` "Lab 4: REST API for per-period indicator averages (backend)".
- Your changes: none to the code. I tried the endpoint in `/api/docs`.

## Prompt 5 – a deprecation warning
- Tool and model: Claude (claude.ai), Claude Sonnet 5.5 (`claude-sonnet-5-5`)
- Date: 2026-12-02
- Prompt: [pasted the output of `python -m pytest`: 109 passed, 2 warnings (`HTTP_422_UNPROCESSABLE_ENTITY` is deprecated)]
- Result: one line in `period_average_api.py`: `HTTP_422_UNPROCESSABLE_CONTENT` instead of `HTTP_422_UNPROCESSABLE_ENTITY`. This is part of the commit of Prompt 5.
- Your changes: I made the change by hand and ran the tests again: 109 passed, no warnings.

## Prompt 6 – the client-side page and the JavaScript modules
- Tool and model: Claude (claude.ai), Claude Sonnet 5.5 (`claude-sonnet-5-5`)
- Date: 2026-12-02
- Prompt: [pasted the output of `python -m pytest`: 109 passed]
- Result: `app/templates/base.html` (navigation), `app/templates/period_averages.html`, `app/controllers/period_average_page_controller.py`, `app/main.py` (static files), `app/static/js/api-client.js`, `period-averages-model.js`, `period-averages-view.js`, `period-averages-page.js`, and `tests/test_period_average_page_controller.py`. Commits: `5e3dc62` "Lab 4: client-side data access and model (frontend)" and `03bfc03` "Lab 4: client-side rendered filters, table and chart (frontend)".
- Your changes: I opened `/period-averages` in the browser and checked the drop-downs, the countries, the table and the chart. The first run of the tests had one failure (Prompt 7).

## Prompt 7 – a failing test
- Tool and model: Claude (claude.ai), Claude Sonnet 5.5 (`claude-sonnet-5-5`)
- Date: 2026-12-02
- Prompt: [pasted the output of `python -m pytest`: 121 collected, 1 failed: `test_the_shell_loads_chartjs_and_the_page_module`]
- Result: a one-line change of a regular expression in `tests/test_period_average_page_controller.py`: `url_for` writes the complete address (`http://testserver/static/...`), not only the path. The page itself was correct.
- Your changes: I changed the line by hand and ran the tests: 121 passed.

## Prompt 8 – screenshots and the results document
- Tool and model: Claude (claude.ai), Claude Sonnet 5.5 (`claude-sonnet-5-5`)
- Date: 2026-12-02
- Prompt: [attached capturi-L4.zip with the screenshots] cred ca astea sunt toate? de ceva fac altele
- Result: a draft of `docs/lab4_results.md` (requests of Task 4.1, comparison of Task 4.2) and the list of the two missing screenshots (`/api/countries` and the 422 of FastAPI).
- Your changes: I took the two missing screenshots (the last one, `/api/countries`, on 2026-12-15) and added the images to `docs/img/`.

## Prompt 9 – the continuation screenshots
- Tool and model: Claude (claude.ai), Claude Sonnet 5.5 (`claude-sonnet-5-5`)
- Date: 2026-12-02
- Prompt: la asta mai am inca o parte sau doua pentru ca nu incapea intr-o singura captura. asta la server? [then, with two more screenshots:] astea cred ca sunt continuarea de la api period averages
- Result: the identification of the screenshots (the 422 body of FastAPI; the rest of the 200 response; the 422 as OpenAPI documents it) and the texts for them in `docs/lab4_results.md`.
- Your changes: I renamed the files (`lab4_api_200_series.png`, `lab4_api_openapi_422.png`, `lab4_api_422_validation.png`) and added them with the texts.

## Prompt 10 – the order of the results document
- Tool and model: Claude (claude.ai), Claude Sonnet 5.5 (`claude-sonnet-5-5`)
- Date: 2026-12-02
- Prompt: [attached the current docs/lab4_results.md] deci asta e md pana acum. nu prea imi par imaginile in ordine sincer
- Result: `docs/lab4_results.md` with the sections and images in a logical order (lookup lists, 200, 404, 422 of the service, 422 of FastAPI, then the page and the comparison); the browser address with `%26` corrected. Commit: `4c9b60b` "Lab 4: task results (API requests, client-side page, comparison)".
- Your changes: titled the last section "Task 4.4: why DTOs and not the domain types".
