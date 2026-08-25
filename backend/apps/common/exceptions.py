"""Consistent API error responses for the React frontend."""

from rest_framework import status
from rest_framework.exceptions import (
    AuthenticationFailed,
    MethodNotAllowed,
    NotAuthenticated,
    NotFound,
    PermissionDenied,
    Throttled,
    ValidationError,
)
from rest_framework.response import Response
from rest_framework.views import exception_handler


ERROR_CODES = {
    ValidationError: "validation_error",
    AuthenticationFailed: "authentication_failed",
    NotAuthenticated: "authentication_failed",
    PermissionDenied: "permission_denied",
    NotFound: "not_found",
    MethodNotAllowed: "method_not_allowed",
    Throttled: "throttled",
}


def _build_error_payload(code: str, message: str, details=None) -> dict:
    payload = {
        "error": {
            "code": code,
            "message": message,
        }
    }
    if details is not None:
        payload["error"]["details"] = details
    return payload


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is not None:
        code = ERROR_CODES.get(type(exc), "api_error")
        message = str(exc.detail) if hasattr(exc, "detail") and isinstance(exc.detail, str) else "Request failed."

        details = None
        if hasattr(exc, "detail"):
            if isinstance(exc.detail, dict):
                details = exc.detail
                message = "Invalid input."
            elif isinstance(exc.detail, list):
                details = {"non_field_errors": exc.detail}
                message = "Invalid input."

        if isinstance(exc, AuthenticationFailed):
            message = "Invalid email or password."
            details = None
        elif isinstance(exc, NotAuthenticated):
            message = "Authentication credentials were not provided."
            details = None
        elif isinstance(exc, PermissionDenied):
            message = "You do not have permission to perform this action."
        elif isinstance(exc, NotFound):
            message = "Resource not found."
        elif isinstance(exc, MethodNotAllowed):
            message = "Method not allowed."
        elif isinstance(exc, Throttled):
            message = "Request was throttled. Please try again later."

        response.data = _build_error_payload(code, message, details)
        return response

    return Response(
        _build_error_payload("server_error", "An unexpected error occurred."),
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
