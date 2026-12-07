"""Shared HTTP client for calls to internal services."""
import json
import urllib.request


class HttpClient:
    def __init__(self, base_url):
        self.base_url = base_url.rstrip("/")

    def get(self, path, timeout=None):
        """GET a JSON document.

        There is no default timeout: with timeout=None the call waits for as
        long as the server keeps the connection open. Nothing above this
        service sets a deadline either.

        Raises urllib.error.URLError on network failure or timeout, and
        ValueError when the body is not JSON. The API gateway that calls this
        service turns either into a 502 for the user.
        """
        with urllib.request.urlopen(self.base_url + path, timeout=timeout) as resp:
            return json.loads(resp.read())
