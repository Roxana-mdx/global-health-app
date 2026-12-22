"""The one place that knows how to build each service (dependency injection)."""
from __future__ import annotations

from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.repositories.analysis_repository import AnalysisRepository
from app.repositories.observation_repository import ObservationRepository
from app.repositories.period_average_repository import PeriodAverageRepository
from app.services.analysis_service import AnalysisService
from app.services.etl_service import EtlService
from app.services.observation_service import ObservationService
from app.services.period_average_service import PeriodAverageService


def get_observation_service(
    session: Annotated[Session, Depends(get_db)],
) -> ObservationService:
    """get_db opens a session, the repository receives it, the service receives the repository."""
    return ObservationService(ObservationRepository(session))


def get_period_average_service(
    session: Annotated[Session, Depends(get_db)],
) -> PeriodAverageService:
    return PeriodAverageService(PeriodAverageRepository(session))


def get_analysis_service(
    session: Annotated[Session, Depends(get_db)],
) -> AnalysisService:
    return AnalysisService(AnalysisRepository(session))


def get_etl_service() -> EtlService:
    return EtlService() 