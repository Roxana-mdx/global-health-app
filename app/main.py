"""Create the application and include the routers. Nothing else."""
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.controllers import (
    etl_controller,
    observation_controller,
    period_average_page_controller,
)
from app.controllers.api import (
    API_DOCS_URL,
    analysis_api,
    period_average_api,
    reference_data_api,
)

STATIC_DIR = Path(__file__).resolve().parent / "static"


def create_app() -> FastAPI:
    # The JSON API is described at /api/openapi.json and can be tried at /api/docs.
    # The HTML routers use include_in_schema=False, so only the JSON routes appear there.
    app = FastAPI(
        title="Global Health Data Platform",
        openapi_url="/api/openapi.json",
        docs_url=API_DOCS_URL,
        redoc_url=None,
    )
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
    app.include_router(observation_controller.router)
    app.include_router(etl_controller.router)
    app.include_router(period_average_page_controller.router)
    app.include_router(reference_data_api.router)
    app.include_router(period_average_api.router)
    app.include_router(analysis_api.router)
    return app


app = create_app()