"""The Plotly figure: built from a prepared Relationship, no database."""
from __future__ import annotations

import json

import pytest

from app.controllers.api import figures
from tests.analysis_samples import RELATIONSHIP, make_relationship


@pytest.fixture
def figure() -> dict:
    return figures.scatter_with_line(RELATIONSHIP)


def test_one_trace_per_region_and_the_regression_line(figure) -> None:
    assert [trace["name"] for trace in figure["data"]] == [
        "Europe & Central Asia",
        "Latin America & Caribbean",
        "Regression line",
    ]
    assert [trace["mode"] for trace in figure["data"]] == ["markers", "markers", "lines"]


def test_every_country_is_a_point_with_its_name(figure) -> None:
    europe = figure["data"][0]

    assert europe["x"] == [5.0, 11.0]
    assert europe["y"] == [11.0, 23.0]
    assert europe["text"] == ["Romania", "France"]


def test_the_line_follows_the_regression(figure) -> None:
    line = figure["data"][-1]

    # intercept 1.0, slope 2.0; the line spans the x of the points (5 to 11)
    assert line["x"] == [5.0, 11.0]
    assert line["y"] == [11.0, 23.0]


def test_the_axes_are_named_with_their_units(figure) -> None:
    assert figure["layout"]["xaxis"]["title"]["text"] == "Current health expenditure (% of GDP)"
    assert figure["layout"]["yaxis"]["title"]["text"] == "Endometriosis prevalence (per 100,000)"


def test_gdp_on_an_axis_is_named_as_log10() -> None:
    relationship = make_relationship(x=RELATIONSHIP.control, control=None)

    figure = figures.scatter_with_line(relationship)

    assert figure["layout"]["xaxis"]["title"]["text"] == "log10 of GDP per capita (current US$)"


def test_a_country_without_a_region_gets_its_own_trace() -> None:
    from dataclasses import replace

    points = (replace(RELATIONSHIP.points[0], region=None),)

    figure = figures.scatter_with_line(make_relationship(points=points))

    assert figure["data"][0]["name"] == "No region"


def test_the_figure_is_plain_json(figure) -> None:
    assert json.loads(json.dumps(figure)) == figure
