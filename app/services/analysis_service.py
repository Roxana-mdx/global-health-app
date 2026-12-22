"""Business rules for the analyses: how two indicators go together, and confounding.

The service computes numbers and knows nothing about HTTP, colours or axes.
"""
from __future__ import annotations

import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
from statsmodels.regression.linear_model import RegressionResultsWrapper

from app.domain import (
    CountryPoint,
    Correlation,
    Relationship,
    RelationshipQuery,
    SlopeEstimate,
)
from app.errors import InvalidQueryError, UnknownIndicatorError
from app.repositories.analysis_repository import AnalysisRepository
from app.services.analysis_table import LOG10_INDICATORS, analysis_table, apply_log10
from app.services.sexes import sex_to_average

# The five years before COVID-19: a mean over five years is more robust than one year.
DEFAULT_FIRST_YEAR = 2015
DEFAULT_LAST_YEAR = 2019
# Fewer countries would make a correlation or a slope meaningless.
MIN_COUNTRIES = 10


def _coefficient(fit: RegressionResultsWrapper, name: str) -> SlopeEstimate:
    ci_low, ci_high = fit.conf_int().loc[name]  # 95% by default
    return SlopeEstimate(
        value=float(fit.params[name]),
        ci_low=float(ci_low),
        ci_high=float(ci_high),
        p_value=float(fit.pvalues[name]),
    )


def _validate(query: RelationshipQuery) -> None:
    if query.first_year > query.last_year:
        raise InvalidQueryError(
            f"first_year {query.first_year} is after last_year {query.last_year}"
        )
    if query.x_code == query.y_code:
        raise InvalidQueryError("x and y must be two different indicators")
    if query.control_code in (query.x_code, query.y_code):
        raise InvalidQueryError("the control must differ from x and from y")


class AnalysisService:
    def __init__(self, repository: AnalysisRepository) -> None:
        self._repository = repository

    def relationship(self, query: RelationshipQuery) -> Relationship:
        """Correlations of y with x, the slope of y on x and, with a control, the slope of
        y on x among countries with the same value of the control."""
        _validate(query)
        codes = [query.x_code, query.y_code]
        if query.control_code:
            codes.append(query.control_code)

        known = self._repository.find_indicators(codes)
        for code in codes:
            if code not in known:
                raise UnknownIndicatorError(f"unknown indicator {code!r}")

        available = self._repository.sexes_of_indicators(codes)
        sex_of = {code: sex_to_average(available.get(code, ())) for code in codes}
        rows = self._repository.country_means(sex_of, query.first_year, query.last_year)

        table = apply_log10(analysis_table(rows))
        wanted = {"x": query.x_code, "y": query.y_code}
        if query.control_code:
            wanted["control"] = query.control_code
        missing = [code for code in codes if code not in table.columns]
        if missing:
            raise InvalidQueryError(
                f"no values between {query.first_year} and {query.last_year} for: "
                + ", ".join(missing)
            )
        pairs = table[list(wanted.values())].dropna()
        pairs.columns = list(wanted)  # x, y and (maybe) control: the names of the formulas
        if len(pairs) < MIN_COUNTRIES:
            raise InvalidQueryError(
                f"only {len(pairs)} countries have all the values; at least "
                f"{MIN_COUNTRIES} are needed"
            )

        for name, code in wanted.items():
            if pairs[name].nunique() < 2:
                raise InvalidQueryError(f"{code} has the same value in every country")

        pearson = stats.pearsonr(pairs["x"], pairs["y"])
        spearman = stats.spearmanr(pairs["x"], pairs["y"])
        simple_fit = smf.ols("y ~ x", data=pairs).fit()
        controlled_fit = (
            smf.ols("y ~ x + control", data=pairs).fit() if query.control_code else None
        )

        index = pairs.index.to_frame(index=False)
        points = tuple(
            CountryPoint(iso3, name, region, float(x), float(y))
            for (iso3, name, region, x, y) in zip(
                index["country_iso3"],
                index["country_name"],
                index["region"],
                pairs["x"],
                pairs["y"],
            )
        )
        return Relationship(
            x=known[query.x_code],
            y=known[query.y_code],
            control=known[query.control_code] if query.control_code else None,
            log10_codes=tuple(code for code in codes if code in LOG10_INDICATORS),
            sexes=tuple((code, sex_of[code]) for code in codes),
            first_year=query.first_year,
            last_year=query.last_year,
            n=len(pairs),
            pearson=Correlation(float(pearson.statistic), float(pearson.pvalue)),
            spearman=Correlation(float(spearman.statistic), float(spearman.pvalue)),
            intercept=float(simple_fit.params["Intercept"]),
            slope=_coefficient(simple_fit, "x"),
            controlled_slope=(
                _coefficient(controlled_fit, "x") if controlled_fit is not None else None
            ),
            points=points,
        )
