"""Shared structured-error model and the error codes common to all services."""

from enum import Enum

from pydantic import BaseModel


class CommonErrorCode(str, Enum):
    """Error codes shared by every HTTP service. Each service defines its own
    ``ErrorCode`` that includes these plus its service-specific codes."""

    UNAUTHORIZED = "UNAUTHORIZED"
    RATE_LIMITED = "RATE_LIMITED"
    INVALID_INPUT = "INVALID_INPUT"
    INTERNAL_ERROR = "INTERNAL_ERROR"
    PATH_NOT_FOUND = "PATH_NOT_FOUND"
    PERMISSION_DENIED = "PERMISSION_DENIED"


class MissReason(str, Enum):
    """Why a search for a copy took none, the nearest miss first."""

    FEW_SHARERS = "few_sharers"
    """A copy in an accepted resolution has too few of them."""
    OTHER_QUALITY = "other_quality"
    """There are copies, all in a resolution that is not accepted."""
    FAILED_BEFORE = "failed_before"
    """The only copies are ones that did not work before."""
    NOT_LISTED = "not_listed"
    """No copy of it is listed."""


class ErrorResponse(BaseModel):
    """The single structured-error shape used by every service.

    ``code`` is a plain ``str`` on the wire so any service's ``ErrorCode``
    serialises in without this package needing to know every code.
    """

    status: str
    code: str
    detail: str

    model_config = {
        "json_schema_extra": {
            "example": {
                "status": "error",
                "code": "UNAUTHORIZED",
                "detail": "Missing API key.",
            }
        }
    }


class NoCandidateResponse(ErrorResponse):
    """A search that took no copy."""

    reason: MissReason
