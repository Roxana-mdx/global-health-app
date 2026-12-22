"""From the long rows of the repository to one row per country (pandas)."""
from __future__ import annotations

import numpy as np
import pandas as pd

from app.domain import CountryValue

# GDP per capita goes from a few hundred to more than 100,000 US$: a few rich countries
# would decide a line. It always enters as log10, so one unit means "ten times richer".
LOG10_INDICATORS = frozenset({"NY.GDP.PCAP.CD"})
NO_REGION = "No region"


def analysis_table(rows: list[CountryValue]) -> pd.DataFrame:
    """Long rows -> one row per country, one column per indicator.

    A country without a value for an indicator gets NaN there.
    """
    long = pd.DataFrame(
        rows,
        columns=["country_iso3", "country_name", "region", "indicator_code", "value"],
    )
    # pandas leaves out rows whose index contains None, so a country without a
    # region would silently disappear from the table.
    long = long.fillna({"region": NO_REGION})
    return long.pivot(
        index=["country_iso3", "country_name", "region"],
        columns="indicator_code",
        values="value",
    )


def apply_log10(table: pd.DataFrame) -> pd.DataFrame:
    """A copy in which the columns of LOG10_INDICATORS are log10 of their values.

    A value that is not positive has no logarithm and becomes NaN.
    """
    result = table.copy()
    for code in LOG10_INDICATORS & set(result.columns):
        positive = result[code].where(result[code] > 0)
        result[code] = np.log10(positive)
    return result
