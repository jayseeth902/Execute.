"""
Purpose:
    Define custom exceptions for ingestion and routing.
Inputs:
    N/A.
Outputs:
    Exception subclasses.
Public API:
    IngestionError, RoutingError
Dependencies:
    None.
Implementation details:
    - Thin subclasses of Exception for targeted error handling.
"""

from __future__ import annotations


class IngestionError(Exception):
    pass


class RoutingError(Exception):
    pass
