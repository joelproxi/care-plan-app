from rest_framework.response import Response
from rest_framework import status
from typing import Any, Optional
from .enums import SuccessMessage, ErrorCode


class SuccessResponse(Response):
    """
    A unified DRF Response wrapper for successful operations.
    Format:
    {
        "success": true,
        "message": "...",
        "data": { ... }
    }
    """

    def __init__(
        self,
        data: Any = None,
        message: str = SuccessMessage.OPERATION_SUCCESSFUL.value,
        status_code: int = status.HTTP_200_OK,
        **kwargs,
    ):
        body = {
            "success": True,
            "message": message,
        }

        if data is not None:
            body["data"] = data

        super().__init__(data=body, status=status_code, **kwargs)


class ErrorResponse(Response):
    """
    A unified DRF Response wrapper for error operations.
    Format:
    {
        "success": false,
        "error": {
            "code": "ERROR_CODE",
            "message": "Description de l'erreur",
            "details": { ... }
        }
    }
    """

    def __init__(
        self,
        error_code: ErrorCode,
        message: str | None = None,
        details: dict | None = None,
        status_code: int = status.HTTP_400_BAD_REQUEST,
        **kwargs,
    ):
        body = {
            "success": False,
            "error": {
                "code": error_code.value,
                "message": message or error_code.default_message,
            },
        }

        if details:
            body["error"]["details"] = details

        super().__init__(data=body, status=status_code, **kwargs)
