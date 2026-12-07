"""Shared HTTP client for calls to internal services."""
import json
import urllib.request

DEFAULT_TIMEOUT_SECONDS = 5.0


class HttpClient:
    def __init__(self, base_url, timeout=DEFAULT_TIMEOUT_SECONDS):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def get(self, path):
        """GET a JSON document. Every request uses the client's timeout.

        Raises urllib.error.URLError on network failure or timeout, and
        ValueError when the body is not JSON. The API gateway that calls this
        service turns either into a 502 for the user.
        """
        with urllib.request.urlopen(self.base_url + path, timeout=self.timeout) as resp:
            return json.loads(resp.read())
