from django.conf import settings

from .enums import ErrorCode
from .responses import ErrorResponse


class APISecurityMiddleware:
    """
    Middleware to validate X-Api-Key and X-App-Origin headers.
    Exempts ADMIN and STATIC paths.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Exemptions
        path = request.path
        if path.startswith('/admin/') or path.startswith('/static/'):
            return self.get_response(request)

        # Check API Key
        api_key = request.headers.get('X-Api-Key')
        if not api_key:
            return ErrorResponse(
                error_code=ErrorCode.MISSING_API_KEY,
                status_code=403
            )
        
        if api_key != settings.API_KEY:
            return ErrorResponse(
                error_code=ErrorCode.INVALID_API_KEY,
                status_code=403
            )

        # Check App Origin
        app_origin = request.headers.get('X-App-Origin')
        if not app_origin or app_origin not in settings.ALLOWED_APP_ORIGINS:
            return ErrorResponse(
                error_code=ErrorCode.MISSING_APP_ORIGIN,
                status_code=403
            )

        # Logic passed
        return self.get_response(request)
