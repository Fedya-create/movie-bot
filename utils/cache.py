from functools import wraps
import time

cache_store = {}

def ttl_cache(seconds: int = 30):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            key = str(args) + str(kwargs)
            now = time.time()
            if key in cache_store:
                result, timestamp = cache_store[key]
                if now - timestamp < seconds:
                    return result
            result = await func(*args, **kwargs)
            cache_store[key] = (result, now)
            return result
        return wrapper
    return decorator