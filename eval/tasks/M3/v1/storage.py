"""Object storage and safe object names."""
import re

ALLOWED_EXTENSIONS = {"png", "jpg", "webp"}


class SafeName(str):
    """A file name that is safe to use as the last segment of a storage key.

    Instances are only created by SafeName.parse, which the HTTP layer calls on
    the client-supplied name before anything else sees it: path separators and
    dots other than the extension dot are removed, and the extension must be
    in ALLOWED_EXTENSIONS. A SafeName never contains "/" or "..".
    """

    @classmethod
    def parse(cls, raw: str) -> "SafeName":
        stem, _, ext = raw.rpartition(".")
        stem = re.sub(r"[^A-Za-z0-9_-]", "", stem)
        if not stem or ext.lower() not in ALLOWED_EXTENSIONS:
            raise ValueError("unsupported file name")
        return cls(f"{stem}.{ext.lower()}")


class StorageError(Exception):
    pass


class Storage:
    def put(self, key: str, data: bytes) -> None:
        """Store an object. Raises StorageError when the write fails."""
        raise NotImplementedError
