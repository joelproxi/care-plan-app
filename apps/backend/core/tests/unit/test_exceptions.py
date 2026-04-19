import pytest
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError

from core.enums import ErrorCode
from core.exceptions import AppAPIException, custom_exception_handler


@pytest.mark.parametrize(
    "exception, expected_code, expected_status",
    [
        (ValidationError({"field": ["error"]}), ErrorCode.VALIDATION_ERROR, 400),
        (AppAPIException(ErrorCode.USER_NOT_FOUND), ErrorCode.USER_NOT_FOUND, 400),
        (PermissionDenied(), ErrorCode.PERMISSION_DENIED, 403),
        (NotFound(), ErrorCode.NOT_FOUND, 404),
    ],
    ids=["validation_error", "app_api_error", "permission_denied", "not_found"],
)
def test_custom_exception_handler_parametrized(exception, expected_code, expected_status):
    """Test standard and custom exceptions are formatted correctly with standard codes."""
    context = {}
    response = custom_exception_handler(exception, context)

    assert response.status_code == expected_status
    assert response.data["success"] is False
    assert response.data["error"]["code"] == expected_code.value
    assert "message" in response.data["error"]
