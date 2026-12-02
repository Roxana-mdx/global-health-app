"""REST endpoint: the average of an indicator per period of years, for chosen countries."""
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.controllers.api.schemas import PeriodAveragesResponse
from app.dependencies import get_period_average_service
from app.domain import PeriodAverageQuery
from app.services.period_average_service import (
    DEFAULT_FIRST_YEAR,
    DEFAULT_LAST_YEAR,
    DEFAULT_PERIOD_YEARS,
    InvalidQueryError,
    PeriodAverageService,
    UnknownIndicatorError,
)

router = APIRouter(prefix="/api", tags=["period averages"])


def period_average_query(
    indicator_code: str,
    country: Annotated[
        list[str] | None, Query(description="ISO3 code; repeat it for more countries")
    ] = None,
    first_year: int = DEFAULT_FIRST_YEAR,
    last_year: int = DEFAULT_LAST_YEAR,
    period_years: Annotated[int, Query(ge=1)] = DEFAULT_PERIOD_YEARS,
) -> PeriodAverageQuery:
    """Read the query parameters. FastAPI already answers 422 for malformed values.
    Repeated countries are kept once, in their order."""
    return PeriodAverageQuery(
        indicator_code=indicator_code,
        country_iso3s=tuple(dict.fromkeys(country or ())),
        first_year=first_year,
        last_year=last_year,
        period_years=period_years,
    )


@router.get("/indicators/{indicator_code}/period-averages")
def get_period_averages(
    query: Annotated[PeriodAverageQuery, Depends(period_average_query)],
    service: Annotated[PeriodAverageService, Depends(get_period_average_service)],
) -> PeriodAveragesResponse:
    # The mapping from domain errors to HTTP status codes belongs here: the service
    # knows nothing about HTTP.
    try:
        report = service.get_report(query)
    except UnknownIndicatorError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(error)) from error
    except InvalidQueryError as error:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(error)) from error 
    return PeriodAveragesResponse.from_domain(report)
