from django.conf import settings
from django.http import JsonResponse

from .enums import ErrorCode


class APISecurityMiddleware:
    """
    Middleware to validate X-Api-Key and X-App-Origin headers.
    Exempts ADMIN, STATIC, and DOCS paths.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Exemptions
        path = request.path
        if (
            path.startswith("/admin/")
            or path.startswith("/static/")
            or path.startswith("/api/docs/")
            or path.startswith("/api/schema/")
        ):
            return self.get_response(request)

        # Check API Key
        api_key = request.headers.get("X-Api-Key")
        if not api_key:
            return JsonResponse(
                {
                    "success": False,
                    "error": {
                        "code": ErrorCode.MISSING_API_KEY.value,
                        "message": str(ErrorCode.MISSING_API_KEY.default_message),
                    },
                },
                status=403,
            )

        if api_key != settings.API_KEY:
            return JsonResponse(
                {
                    "success": False,
                    "error": {
                        "code": ErrorCode.INVALID_API_KEY.value,
                        "message": str(ErrorCode.INVALID_API_KEY.default_message),
                    },
                },
                status=403,
            )

        # Check App Origin
        app_origin = request.headers.get("X-App-Origin")
        if not app_origin or app_origin not in settings.ALLOWED_APP_ORIGINS:
            return JsonResponse(
                {
                    "success": False,
                    "error": {
                        "code": ErrorCode.MISSING_APP_ORIGIN.value,
                        "message": str(ErrorCode.MISSING_APP_ORIGIN.default_message),
                    },
                },
                status=403,
            )

        # Logic passed
        return self.get_response(request)
