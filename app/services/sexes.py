"""Which sex of an indicator is averaged (shared by the period averages and the analyses)."""
from __future__ import annotations

from app.models import Sex


def sex_to_average(available: tuple[Sex, ...]) -> Sex:
    """Both sexes when stored; otherwise the only sex the indicator has.

    A male and a female value must never count as two observations of the same
    year. The IHME indicators of this project are stored for females only.
    """
    if Sex.BOTH in available or len(available) != 1:
        return Sex.BOTH
    return available[0]
