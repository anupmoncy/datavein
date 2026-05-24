from __future__ import annotations
from pathlib import Path


class StorageBackend:
    """Abstracted warehouse I/O (local filesystem or S3)."""

    def __init__(self, warehouse: str = "file:///~/datavein-data/warehouse"):
        self.warehouse = warehouse

    @property
    def is_local(self) -> bool:
        return self.warehouse.startswith("file://")

    @property
    def is_s3(self) -> bool:
        return self.warehouse.startswith("s3://")

    def resolve_path(self, *parts: str) -> str:
        if self.is_local:
            base = self.warehouse.removeprefix("file://")
            return str(Path(base).expanduser().joinpath(*parts))
        return "/".join([self.warehouse.rstrip("/"), *parts])

    def fs(self):
        """Return a filesystem object compatible with PyArrow / PyIceberg."""
        if self.is_local:
            import pyarrow.fs as pafs
            return pafs.LocalFileSystem()
        if self.is_s3:
            try:
                import s3fs
                return s3fs.S3FileSystem()
            except ImportError:
                raise ImportError(
                    "Install datavein[s3] for S3 support: pip install 'datavein[s3]'"
                )
        raise ValueError(f"Unsupported warehouse scheme: {self.warehouse}")
