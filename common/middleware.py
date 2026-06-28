from .i18n import activate_request_locale


class LocaleMiddleware:
    """Activate Django locale per request for API messages and serializers."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        activate_request_locale(request)
        response = self.get_response(request)
        response['Content-Language'] = getattr(request, 'LANGUAGE_CODE', 'en')
        return response
