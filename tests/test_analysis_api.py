"""The relationship endpoint: its JSON shape and its status codes."""
from __future__ import annotations

import pytest

from app.database import get_db
from app.dependencies import get_analysis_service
from app.errors import InvalidQueryError, UnknownIndicatorError
from app.main import app
from tests.analysis_samples import ENDO, GDP, HEALTH, RELATIONSHIP

URL = "/api/analysis/relationship"
PARAMS = {"x": HEALTH.code, "y": ENDO.code}


class FakeService:
    """Returns a prepared relationship (or raises a prepared error) and records the queries."""

    def __init__(self, error: Exception | None = None) -> None:
        self.error = error
        self.queries = []

    def relationship(self, query):
        self.queries.append(query)
        if self.error is not None:
            raise self.error
        return RELATIONSHIP


def _use(service: FakeService) -> FakeService:
    app.dependency_overrides[get_analysis_service] = lambda: service
    return service


def test_the_answer_has_the_documented_shape(client) -> None:
    _use(FakeService())

    response = client.get(URL, params=PARAMS)

    assert response.status_code == 200
    body = response.json()
    assert set(body) == {
        "x", "y", "control", "log10_codes", "sexes", "first_year", "last_year", "n",
        "pearson", "spearman", "intercept", "slope", "controlled_slope", "figure",
    }
    assert body["x"] == {
        "code": HEALTH.code, "name": "Current health expenditure", "unit": "% of GDP",
    }
    assert body["control"]["code"] == GDP.code
    assert body["log10_codes"] == [GDP.code]
    assert body["sexes"] == {HEALTH.code: "BTSX", ENDO.code: "FMLE", GDP.code: "BTSX"}
    assert body["pearson"] == {"coefficient": 0.5, "p_value": 0.01}
    assert body["slope"] == {"value": 2.0, "ci_low": 1.0, "ci_high": 3.0, "p_value": 0.001}
    assert body["controlled_slope"]["value"] == 0.1


def test_the_figure_travels_inside_the_answer(client) -> None:
    _use(FakeService())

    figure = client.get(URL, params=PARAMS).json()["figure"]

    assert [trace["name"] for trace in figure["data"]][-1] == "Regression line"
    assert "xaxis" in figure["layout"]


def test_query_parameters_reach_the_service(client) -> None:
    service = _use(FakeService())

    client.get(URL, params={**PARAMS, "control": GDP.code, "first_year": 2010, "last_year": 2014})

    query = service.queries[0]
    assert (query.x_code, query.y_code, query.control_code) == (HEALTH.code, ENDO.code, GDP.code)
    assert (query.first_year, query.last_year) == (2010, 2014)


def test_missing_parameters_take_their_defaults(client) -> None:
    service = _use(FakeService())

    client.get(URL, params=PARAMS)

    query = service.queries[0]
    assert (query.first_year, query.last_year, query.control_code) == (2015, 2019, None)


def test_an_empty_control_means_no_control(client) -> None:
    # An empty select of a form is sent as control=
    service = _use(FakeService())

    client.get(URL, params={**PARAMS, "control": ""})

    assert service.queries[0].control_code is None


@pytest.mark.parametrize(
    "params",
    [{"y": ENDO.code}, {"x": HEALTH.code}, {**PARAMS, "first_year": "abc"}],
)
def test_malformed_requests_are_rejected_before_the_service_is_called(client, params) -> None:
    service = _use(FakeService())

    response = client.get(URL, params=params)

    assert response.status_code == 422
    assert service.queries == []


@pytest.mark.parametrize(
    ("error", "status_code"),
    [(UnknownIndicatorError("unknown indicator 'X'"), 404), (InvalidQueryError("no"), 422)],
)
def test_service_errors_become_http_errors(client, error, status_code) -> None:
    _use(FakeService(error=error))

    response = client.get(URL, params=PARAMS)

    assert response.status_code == status_code
    assert response.json() == {"detail": str(error)}


def test_the_endpoint_is_in_the_openapi_description(client) -> None:
    paths = client.get("/api/openapi.json").json()["paths"]

    assert "get" in paths[URL]


# ---- through all the layers, on the seed data of conftest ----

@pytest.fixture
def full_stack(client, session, seeded):
    app.dependency_overrides[get_db] = lambda: session
    return client


def test_full_stack_unknown_indicator_is_404(full_stack) -> None:
    response = full_stack.get(URL, params={"x": "NOPE", "y": ENDO.code})

    assert response.status_code == 404
    assert response.json() == {"detail": "unknown indicator 'NOPE'"}


def test_full_stack_an_indicator_without_values_is_422(full_stack) -> None:
    # In the seed data endometriosis is stored for two sexes and for neither of them as
    # "both sexes", so the service does not mix them: it finds no value to average.
    response = full_stack.get(URL, params=PARAMS)

    assert response.status_code == 422
    assert response.json() == {
        "detail": "no values between 2015 and 2019 for: ENDO_PREV_ASR"
    }
