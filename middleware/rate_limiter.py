from functools import wraps
import time
from flask import request
from utils.response_utils import error_response

_REQUEST_LOG = {}  # In-memory rate limiting dictionary for development prototype

def rate_limit(requests_per_minute=60):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            ip = request.remote_addr or '127.0.0.1'
            current_time = time.time()
            window_start = current_time - 60

            # Filter requests in the last minute
            timestamps = _REQUEST_LOG.get(ip, [])
            timestamps = [t for t in timestamps if t > window_start]

            if len(timestamps) >= requests_per_minute:
                return error_response(
                    message="Rate limit exceeded. Please try again in a minute.",
                    status_code=429
                )

            timestamps.append(current_time)
            _REQUEST_LOG[ip] = timestamps
            return fn(*args, **kwargs)
        return wrapper
    return decorator
