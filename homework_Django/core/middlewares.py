import time

from django.http import JsonResponse

from .utils import rate_limit_storage


class RateLimitMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self.max_requests = 5
        self.window_seconds = 60
        self.restricted_paths = {"/restricted-area/"}

    def __call__(self, request):
        if request.path in self.restricted_paths:
            client_ip = self._get_client_ip(request)
            key = f"{client_ip}:{request.path}"
            current_time = time.time()

            requests = rate_limit_storage.get(key, [])
            requests = [timestamp for timestamp in requests if current_time - timestamp < self.window_seconds]

            if len(requests) >= self.max_requests:
                response = JsonResponse(
                    {"message": "Rate limit exceeded. Try again later."}
                )
                response.status_code = 429
                return response

            requests.append(current_time)
            rate_limit_storage[key] = requests

        return self.get_response(request)

    @staticmethod
    def _get_client_ip(request):
        forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        return request.META.get("REMOTE_ADDR", "unknown")
