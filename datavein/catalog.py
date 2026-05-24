from __future__ import annotations
from typing import List


class DataveinCatalog:
    """Manages Iceberg table registrations via PyIceberg."""

    def __init__(self, uri: str = "sqlite:///datavein.db", name: str = "default"):
        self.uri = uri
        self.name = name
        self._catalog = None

    def connect(self) -> "DataveinCatalog":
        from pyiceberg.catalog import load_catalog
        self._catalog = load_catalog(self.name, **{"uri": self.uri})
        return self

    def list_namespaces(self) -> List:
        self._require_connected()
        return self._catalog.list_namespaces()

    def list_tables(self, namespace: str) -> List:
        self._require_connected()
        return self._catalog.list_tables(namespace)

    def load_table(self, identifier: str):
        self._require_connected()
        return self._catalog.load_table(identifier)

    def create_namespace(self, namespace: str, **properties) -> None:
        self._require_connected()
        self._catalog.create_namespace(namespace, properties=properties)

    def _require_connected(self) -> None:
        if self._catalog is None:
            raise RuntimeError("Not connected. Call connect() first.")
