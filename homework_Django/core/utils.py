import json
import time
from datetime import datetime


class InMemoryCache:
    def __init__(self):
        self.storage = {}

    def get(self, key):
        item = self.storage.get(key)
        if item is None:
            return None

        expires_at, value = item
        if expires_at < time.time():
            self.storage.pop(key, None)
            return None
        return value

    def set(self, key, value, ttl_seconds: int = 60):
        self.storage[key] = (time.time() + ttl_seconds, value)


custom_cache = InMemoryCache()
rate_limit_storage = {}


def parse_json_body(request):
    try:
        return json.loads(request.body.decode("utf-8") or "{}"), None
    except json.JSONDecodeError:
        return None, "Request body must contain valid JSON."


def parse_iso_date(value, field_name: str):
    if not isinstance(value, str):
        return None, f"{field_name} must be a string in DD-MM-YYYY or YYYY-MM-DD format."

    for date_format in ("%d-%m-%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(value, date_format).date(), None
        except ValueError:
            continue
    return None, f"{field_name} must be in DD-MM-YYYY or YYYY-MM-DD format."


def get_next_task_id(tasks):
    if not tasks:
        return 1
    return max(task.id for task in tasks) + 1
