"""The lookup endpoints, through the whole stack on the seed data of conftest."""
from __future__ import annotations

import pytest

from app.database import get_db
from app.main import app


@pytest.fixture
def api(client, session, seeded):
    """The TestClient with the real routes and the seeded test session."""
    app.dependency_overrides[get_db] = lambda: session
    return client


def test_regions_are_listed_once_and_sorted(api) -> None:
    response = api.get("/api/regions")

    assert response.status_code == 200
    assert response.json() == [
        "Europe & Central Asia",
        "Latin America & Caribbean",
        "Sub-Saharan Africa",
    ]


def test_countries_use_the_public_field_names(api) -> None:
    response = api.get("/api/countries")

    assert response.status_code == 200
    assert response.json() == [
        {"iso3": "BRA", "name": "Brazil"},
        {"iso3": "FRA", "name": "France"},
        {"iso3": "KEN", "name": "Kenya"},
        {"iso3": "ROU", "name": "Romania"},
    ]


def test_countries_can_be_limited_to_one_region(api) -> None:
    response = api.get("/api/countries", params={"region": "Europe & Central Asia"})

    assert response.status_code == 200
    assert [c["iso3"] for c in response.json()] == ["FRA", "ROU"]


def test_an_unknown_region_gives_an_empty_list(api) -> None:
    response = api.get("/api/countries", params={"region": "Atlantis"})

    assert response.status_code == 200
    assert response.json() == []


def test_indicators_have_code_and_plain_name(api) -> None:
    response = api.get("/api/indicators")

    assert response.status_code == 200
    assert response.json() == [
        {"code": "ENDO_PREV_ASR", "name": "Endometriosis - Prevalence (age-standardized rate)"},
        {"code": "SH.XPD.CHEX.GD.ZS", "name": "Current health expenditure (% of GDP)"},
    ]


def test_openapi_describes_the_json_routes_but_not_the_html_pages(client) -> None:
    response = client.get("/api/openapi.json")

    paths = response.json()["paths"]
    assert {"/api/regions", "/api/countries", "/api/indicators"} <= set(paths)
    assert "/" not in paths
    assert "/actions/extract" not in paths
