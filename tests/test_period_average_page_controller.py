"""The page shell: the HTML and the four scripts are served, without a database."""
from __future__ import annotations

import re

import pytest

from app.controllers.period_average_page_controller import MAX_CHART_COUNTRIES
from app.main import STATIC_DIR
from app.services.period_average_service import DEFAULT_FIRST_YEAR, DEFAULT_LAST_YEAR

SCRIPTS = [
    "api-client.js",
    "period-averages-model.js",
    "period-averages-view.js",
    "period-averages-page.js",
]
CONTROL_IDS = [
    "indicator", "region", "period-years", "country-summary",
    "country-list", "status", "averages-chart", "averages-table",
]


def test_the_shell_is_an_html_page_with_the_controls_the_script_fills(client) -> None:
    response = client.get("/period-averages")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    for element_id in CONTROL_IDS:
        assert f'id="{element_id}"' in response.text


def test_the_shell_contains_no_data(client) -> None:
    # The server sends an almost empty page: the data comes later, as JSON.
    html = client.get("/period-averages").text

    assert "<option" not in html
    assert "<tr" not in html
    assert "Romania" not in html


def test_the_shell_loads_chartjs_and_the_page_module(client) -> None:
    html = client.get("/period-averages").text

    assert "chart.js@4.4.1" in html
    assert re.search(r'<script type="module" src="[^"]*/static/js/period-averages-page\.js">', html)


def test_the_server_passes_the_defaults_to_the_script(client) -> None:
    html = client.get("/period-averages").text

    assert f'data-first-year="{DEFAULT_FIRST_YEAR}"' in html
    assert f'data-last-year="{DEFAULT_LAST_YEAR}"' in html
    assert f'data-max-countries="{MAX_CHART_COUNTRIES}"' in html


def test_the_shell_links_to_the_api_documentation(client) -> None:
    assert 'href="/api/docs"' in client.get("/period-averages").text


def test_the_navigation_marks_the_current_page(client) -> None:
    html = client.get("/period-averages").text

    assert 'href="/"' in html
    assert re.search(r'href="/period-averages"\s+aria-current="page"', html)
    assert html.count("aria-current") == 1


@pytest.mark.parametrize("name", SCRIPTS)
def test_each_script_is_served_as_javascript(client, name: str) -> None:
    response = client.get(f"/static/js/{name}")

    assert response.status_code == 200
    assert "javascript" in response.headers["content-type"]
    assert response.text.strip()


def test_every_module_imported_by_a_script_exists() -> None:
    for name in SCRIPTS:
        source = (STATIC_DIR / "js" / name).read_text(encoding="utf-8")
        for imported in re.findall(r'from "\./([^"]+)"', source):
            assert (STATIC_DIR / "js" / imported).exists(), f"{name} imports {imported}"


def test_the_page_is_not_in_the_openapi_description(client) -> None:
    paths = client.get("/api/openapi.json").json()["paths"]

    assert "/period-averages" not in paths
    assert not any(path.startswith("/static") for path in paths)
