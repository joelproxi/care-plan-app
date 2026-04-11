from rest_framework.views import exception_handler
from rest_framework.exceptions import ValidationError, APIException
from .enums import ErrorCode
from .responses import ErrorResponse


class AppAPIException(APIException):
    """
    Use this exception to raise a specific ErrorCode anywhere in the app.
    e.g. raise AppAPIException(ErrorCode.INVALID_OTP)
    """

    def __init__(
        self,
        error_code: ErrorCode,
        message: str | None = None,
        details: dict | None = None,
        status_code: int = 400,
    ):
        self.status_code = status_code
        self.code = error_code
        self.message = message or error_code.default_message
        self.details = details or {}


def custom_exception_handler(exc, context):
    """
    Custom exception handler for DRF.
    Intercepts all exceptions and formats them via ErrorResponse.
    """
    response = exception_handler(exc, context)

    if response is not None:
        error_code = ErrorCode.INTERNAL_SERVER_ERROR
        message = ""
        details = {}

        if isinstance(exc, AppAPIException):
            error_code = exc.code
            message = exc.message
            details = exc.details
        elif isinstance(exc, ValidationError):
            error_code = ErrorCode.VALIDATION_ERROR
            message = error_code.default_message
            details = response.data
        elif isinstance(exc, APIException):
            if response.status_code == 404:
                error_code = ErrorCode.NOT_FOUND
            elif response.status_code == 401:
                error_code = ErrorCode.AUTHENTICATION_FAILED
            elif response.status_code == 403:
                error_code = ErrorCode.PERMISSION_DENIED
            elif response.status_code == 405:
                error_code = ErrorCode.METHOD_NOT_ALLOWED
            elif response.status_code == 429:
                error_code = ErrorCode.THROTTLED

            if isinstance(response.data, dict) and "detail" in response.data:
                message = str(response.data["detail"])
            elif isinstance(response.data, list):
                message = error_code.default_message
                details = {"errors": response.data}
            else:
                message = str(response.data)

        return ErrorResponse(
            error_code=error_code,
            message=message or error_code.default_message,
            details=details if details else None,
            status_code=response.status_code,
        )

    return response
