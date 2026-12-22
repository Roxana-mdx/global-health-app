"""The long -> wide table and the log10 of GDP: pure pandas, no database."""
from __future__ import annotations

import math

import pandas as pd

from app.domain import CountryValue
from app.services.analysis_table import (
    NO_REGION,
    analysis_table,
    apply_log10,
)

GDP = "NY.GDP.PCAP.CD"
HEALTH = "SH.XPD.CHEX.GD.ZS"


def _row(iso3: str, code: str, value: float, region: str | None = "Europe") -> CountryValue:
    return CountryValue(iso3, iso3.title(), region, code, value)


def test_one_row_per_country_one_column_per_indicator() -> None:
    table = analysis_table(
        [_row("ROU", HEALTH, 5.7), _row("ROU", GDP, 12000.0), _row("FRA", HEALTH, 11.0)]
    )

    assert sorted(table.columns) == [GDP, HEALTH]
    assert table.loc[("ROU", "Rou", "Europe"), HEALTH] == 5.7
    assert len(table) == 2


def test_a_country_without_a_value_gets_nan() -> None:
    table = analysis_table(
        [_row("ROU", HEALTH, 5.7), _row("ROU", GDP, 12000.0), _row("FRA", HEALTH, 11.0)]
    )

    assert math.isnan(table.loc[("FRA", "Fra", "Europe"), GDP])


def test_a_country_without_a_region_is_kept() -> None:
    table = analysis_table([_row("XKX", HEALTH, 3.0, region=None)])

    assert len(table) == 1
    assert table.index[0] == ("XKX", "Xkx", NO_REGION)


def test_only_gdp_goes_through_log10() -> None:
    table = pd.DataFrame({GDP: [100.0, 10000.0], HEALTH: [5.0, 10.0]})

    result = apply_log10(table)

    assert list(result[GDP]) == [2.0, 4.0]
    assert list(result[HEALTH]) == [5.0, 10.0]


def test_log10_does_not_change_the_original_table() -> None:
    table = pd.DataFrame({GDP: [100.0]})

    apply_log10(table)

    assert table[GDP].iloc[0] == 100.0


def test_a_value_that_is_not_positive_becomes_nan() -> None:
    result = apply_log10(pd.DataFrame({GDP: [0.0, -5.0, 1000.0]}))

    assert result[GDP].isna().tolist() == [True, True, False]
