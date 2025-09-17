import time
import logging
from django.utils.deprecation import MiddlewareMixin

request_logger = logging.getLogger("qa.requests")

class RequestLogMiddleware(MiddlewareMixin):
    def process_request(self, request):
        try:
            request._start_time = time.perf_counter()
        except Exception:
            pass

    def process_response(self, request, response):
        try:
            duration_ms = -1.0
            if hasattr(request, "_start_time"):
                duration_ms = (time.perf_counter() - request._start_time) * 1000.0

            request_logger.info(
                "%s %s -> %s (%.2f ms)",
                getattr(request, "method", "?"),
                getattr(request, "get_full_path", lambda: "?")(),
                getattr(response, "status_code", "?"),
                duration_ms,
            )
        except Exception:
            # Никогда не ломаем ответ логированием
            pass
        return response
