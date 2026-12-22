"""Domain errors: what can go wrong in a request, without any mention of HTTP.

The services raise them; the REST controllers decide which status code each one becomes.
"""
from __future__ import annotations


class UnknownIndicatorError(LookupError):
    """The indicator code does not exist."""


class InvalidQueryError(ValueError):
    """The request is well formed but its values make no sense."""
