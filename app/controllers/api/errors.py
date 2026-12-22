"""One place that turns the domain errors into HTTP status codes, for every REST controller."""
from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager

from fastapi import HTTPException, status

from app.errors import InvalidQueryError, UnknownIndicatorError


@contextmanager
def domain_errors_as_http() -> Iterator[None]:
    """Unknown indicator -> 404; a query whose values make no sense -> 422."""
    try:
        yield
    except UnknownIndicatorError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(error)) from error
    except InvalidQueryError as error:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(error)) from error
