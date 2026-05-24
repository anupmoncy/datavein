import pytest
from datavein.table import DataveinTable


def test_full_name():
    tbl = DataveinTable(namespace="analytics", name="events")
    assert tbl.full_name == "analytics.events"


def test_full_name_default_ns():
    tbl = DataveinTable(namespace="default", name="orders")
    assert tbl.full_name == "default.orders"


def test_load_requires_catalog():
    tbl = DataveinTable(namespace="ns", name="tbl")
    with pytest.raises(RuntimeError, match="catalog"):
        tbl.load()


def test_scan_requires_load():
    tbl = DataveinTable(namespace="ns", name="tbl")
    with pytest.raises(RuntimeError, match="load"):
        tbl.scan()


def test_schema_requires_load():
    tbl = DataveinTable(namespace="ns", name="tbl")
    with pytest.raises(RuntimeError, match="load"):
        tbl.schema()
