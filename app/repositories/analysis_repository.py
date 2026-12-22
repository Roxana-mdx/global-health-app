"""Data access for the analyses: PostgreSQL computes the mean of each country.

The repository receives its session, returns domain types and never commits.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence

from sqlalchemy import func, select, tuple_
from sqlalchemy.orm import Session

from app.domain import CountryValue, IndicatorInfo
from app.models import Country, Indicator, Observation, Sex


class AnalysisRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def find_indicators(self, codes: Sequence[str]) -> dict[str, IndicatorInfo]:
        """The known indicators among ``codes``, by code; unknown codes are left out."""
        rows = self._session.execute(
            select(Indicator.code, Indicator.name, Indicator.unit).where(
                Indicator.code.in_(codes)
            )
        )
        return {row.code: IndicatorInfo(row.code, row.name, row.unit) for row in rows}

    def sexes_of_indicators(self, codes: Sequence[str]) -> dict[str, tuple[Sex, ...]]:
        """For each code, the sex codes that its stored observations have."""
        rows = self._session.execute(
            select(Indicator.code, Observation.sex)
            .join(Indicator, Observation.indicator_id == Indicator.indicator_id)
            .where(Indicator.code.in_(codes))
            .distinct()
        )
        found: dict[str, list[Sex]] = {code: [] for code in codes}
        for code, sex in rows:
            found[code].append(Sex(sex))
        return {
            code: tuple(sorted(sexes, key=lambda sex: sex.value))
            for code, sexes in found.items()
        }

    def country_means(
        self, sex_of: Mapping[str, Sex], first_year: int, last_year: int
    ) -> list[CountryValue]:
        """The mean of each indicator per country over the years, one sex per indicator.

        Joining ``country`` keeps out the regional and world aggregates, which are not
        in that table.
        """
        if not sex_of:
            return []
        statement = (
            select(
                Country.iso3,
                Country.name,
                Country.region,
                Indicator.code,
                func.avg(Observation.value).label("value"),
            )
            .join(Observation, Observation.country_iso3 == Country.iso3)
            .join(Indicator, Observation.indicator_id == Indicator.indicator_id)
            .where(
                tuple_(Indicator.code, Observation.sex).in_(
                    [(code, sex.value) for code, sex in sex_of.items()]
                ),
                Observation.year.between(first_year, last_year),
                Observation.value.is_not(None),
            )
            .group_by(Country.iso3, Country.name, Country.region, Indicator.code)
            .order_by(Country.name, Indicator.code)
        )
        return [
            CountryValue(row.iso3, row.name, row.region, row.code, float(row.value))
            for row in self._session.execute(statement)
        ]
