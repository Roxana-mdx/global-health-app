"""REST endpoint: how two indicators go together, and whether a third one explains it."""
from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.controllers.api import figures
from app.controllers.api.errors import domain_errors_as_http
from app.controllers.api.schemas import RelationshipResponse
from app.dependencies import get_analysis_service
from app.domain import RelationshipQuery
from app.services.analysis_service import (
    DEFAULT_FIRST_YEAR,
    DEFAULT_LAST_YEAR,
    AnalysisService,
)

router = APIRouter(prefix="/api/analysis", tags=["analysis"])
Service = Annotated[AnalysisService, Depends(get_analysis_service)]


# The names of the parameters are the names of the fields of the form on the page, so the
# form can be sent as it is.
@router.get("/relationship")
def get_relationship(
    service: Service,
    x: Annotated[str, Query(description="Code of the indicator on the x axis")],
    y: Annotated[str, Query(description="Code of the indicator to explain (y axis)")],
    control: Annotated[
        str | None, Query(description="Code of an indicator to keep at the same level")
    ] = None,
    first_year: int = DEFAULT_FIRST_YEAR,
    last_year: int = DEFAULT_LAST_YEAR,
) -> RelationshipResponse:
    query = RelationshipQuery(x, y, first_year, last_year, control or None)
    with domain_errors_as_http():
        relationship = service.relationship(query)
    return RelationshipResponse.from_domain(relationship, figures.scatter_with_line(relationship))
