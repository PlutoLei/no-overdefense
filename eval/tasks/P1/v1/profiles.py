"""Read access to the profile service."""


class ProfileReader:
    def __init__(self, http):
        self.http = http

    def display_name(self, user_id: int) -> str:
        """Return the user's display name. user_id comes from the authenticated session."""
        doc = self.http.get(f"/profiles/{user_id}")
        return doc["display_name"]
