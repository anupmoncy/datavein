import pytest
from datavein.catalog import get_catalog


def test_get_catalog_returns_connected_catalog(tmp_path):
    catalog = get_catalog(
        "sqlite",
        warehouse=f"file://{tmp_path}/warehouse",
        uri=f"sqlite:///{tmp_path}/catalog.db",
    )
    assert isinstance(catalog.list_namespaces(), list)


def test_get_catalog_sqlite_create_namespace(tmp_path):
    catalog = get_catalog(
        "sqlite",
        warehouse=f"file://{tmp_path}/warehouse",
        uri=f"sqlite:///{tmp_path}/catalog.db",
    )
    catalog.create_namespace("analytics")
    namespaces = [str(ns) for ns in catalog.list_namespaces()]
    assert any("analytics" in ns for ns in namespaces)


def test_get_catalog_reads_env_vars(monkeypatch, tmp_path):
    monkeypatch.setenv("DATAVEIN_CATALOG_TYPE", "sqlite")
    monkeypatch.setenv("DATAVEIN_CATALOG_URI", f"sqlite:///{tmp_path}/catalog.db")
    monkeypatch.setenv("DATAVEIN_WAREHOUSE", f"file://{tmp_path}/warehouse")
    catalog = get_catalog()
    assert isinstance(catalog.list_namespaces(), list)


def test_get_catalog_unsupported_type_raises():
    with pytest.raises(ValueError, match="Unsupported"):
        get_catalog("duckdb")
