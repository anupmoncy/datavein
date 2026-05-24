import pytest
from datavein.catalog import DataveinCatalog


def test_catalog_init_defaults():
    cat = DataveinCatalog()
    assert cat.uri == "sqlite:///datavein.db"
    assert cat.name == "default"


def test_catalog_init_custom_uri():
    cat = DataveinCatalog(uri="sqlite:///test_custom.db", name="test")
    assert cat.uri == "sqlite:///test_custom.db"
    assert cat.name == "test"


def test_catalog_not_connected_list_namespaces():
    cat = DataveinCatalog()
    with pytest.raises(RuntimeError, match="connect"):
        cat.list_namespaces()


def test_catalog_not_connected_list_tables():
    cat = DataveinCatalog()
    with pytest.raises(RuntimeError, match="connect"):
        cat.list_tables("default")


def test_catalog_not_connected_load_table():
    cat = DataveinCatalog()
    with pytest.raises(RuntimeError, match="connect"):
        cat.load_table("default.events")
