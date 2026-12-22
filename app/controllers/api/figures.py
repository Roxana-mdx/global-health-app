"""Plotly figures, built on the server and drawn as they are by the browser.

A Plotly figure is a JSON document: ``data`` (the traces) and ``layout`` (axes, legend).
It belongs to the presentation layer: the services compute numbers and know nothing about
colours or axes.
"""
from __future__ import annotations

import json
from typing import Any

import plotly.graph_objects as go

from app.domain import IndicatorInfo, Relationship
from app.services.analysis_table import NO_REGION


def _axis_title(info: IndicatorInfo, *, log10: bool) -> str:
    title = f"{info.name} ({info.unit})" if info.unit else info.name
    return f"log10 of {title}" if log10 else title


def _as_json_document(figure: go.Figure) -> dict[str, Any]:
    """The figure as plain JSON types, ready to travel inside an answer."""
    return json.loads(figure.to_json())


def scatter_with_line(relationship: Relationship) -> dict[str, Any]:
    """Every country is a point (coloured by region), with the regression line of y on x."""
    by_region: dict[str, list] = {}
    for point in relationship.points:
        by_region.setdefault(point.region or NO_REGION, []).append(point)

    figure = go.Figure()
    for region in sorted(by_region):
        points = by_region[region]
        figure.add_trace(
            go.Scatter(
                x=[p.x for p in points],
                y=[p.y for p in points],
                mode="markers",
                name=region,
                text=[p.country_name for p in points],
                hovertemplate="%{text}<br>x: %{x:.2f}<br>y: %{y:.2f}<extra></extra>",
            )
        )

    xs = [p.x for p in relationship.points]
    low, high = min(xs), max(xs)
    slope = relationship.slope.value
    figure.add_trace(
        go.Scatter(
            x=[low, high],
            y=[relationship.intercept + slope * low, relationship.intercept + slope * high],
            mode="lines",
            name="Regression line",
            hoverinfo="skip",
            line={"dash": "dash"},
        )
    )
    figure.update_layout(
        xaxis_title=_axis_title(relationship.x, log10=relationship.x.code in relationship.log10_codes),
        yaxis_title=_axis_title(relationship.y, log10=relationship.y.code in relationship.log10_codes),
        legend_title_text="Region",
        margin={"l": 60, "r": 20, "t": 30, "b": 50},
    )
    return _as_json_document(figure)
