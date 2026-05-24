from __future__ import annotations
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    import pyarrow as pa
    import pandas as pd
    from datavein.catalog import DataveinCatalog


class DataveinTable:
    """Represents a managed Iceberg table."""

    def __init__(self, namespace: str, name: str, catalog: Optional["DataveinCatalog"] = None):
        self.namespace = namespace
        self.name = name
        self._catalog = catalog
        self._table = None

    @property
    def full_name(self) -> str:
        return f"{self.namespace}.{self.name}"

    def load(self) -> "DataveinTable":
        if self._catalog is None:
            raise RuntimeError(
                "No catalog attached. Pass catalog= when constructing DataveinTable."
            )
        self._table = self._catalog.load_table(self.full_name)
        return self

    def scan(self, **kwargs):
        if self._table is None:
            raise RuntimeError("Table not loaded. Call load() first.")
        return self._table.scan(**kwargs)

    def to_arrow(self) -> "pa.Table":
        return self.scan().to_arrow()

    def to_pandas(self) -> "pd.DataFrame":
        return self.to_arrow().to_pandas()

    def schema(self):
        if self._table is None:
            raise RuntimeError("Table not loaded. Call load() first.")
        return self._table.schema()
