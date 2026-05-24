import pytest
import pyarrow as pa
from pyiceberg.schema import Schema
from pyiceberg.types import LongType, NestedField, StringType

from datavein.catalog import get_catalog
from datavein.table import get_or_create_table, read_at, snapshots, write

TABLE_ID = "test_ns.events"


@pytest.fixture
def catalog(tmp_path):
    return get_catalog(
        "sqlite",
        warehouse=f"file://{tmp_path}/warehouse",
        uri=f"sqlite:///{tmp_path}/catalog.db",
    )


@pytest.fixture
def schema():
    return Schema(
        NestedField(1, "id", LongType(), required=False),
        NestedField(2, "name", StringType(), required=False),
    )


def test_get_or_create_table_creates_new(catalog, schema):
    table = get_or_create_table(catalog, TABLE_ID, schema)
    assert table is not None


def test_get_or_create_table_is_idempotent(catalog, schema):
    t1 = get_or_create_table(catalog, TABLE_ID, schema)
    t2 = get_or_create_table(catalog, TABLE_ID, schema)
    assert t1.schema() == t2.schema()


def test_write_appends_rows(catalog, schema):
    get_or_create_table(catalog, TABLE_ID, schema)
    df = pa.table({"id": [1, 2, 3], "name": ["a", "b", "c"]})
    write(catalog, TABLE_ID, df)
    result = read_at(catalog, TABLE_ID)
    assert result.num_rows == 3


def test_read_at_current_snapshot(catalog, schema):
    get_or_create_table(catalog, TABLE_ID, schema)
    df = pa.table({"id": [10, 20], "name": ["x", "y"]})
    write(catalog, TABLE_ID, df)
    result = read_at(catalog, TABLE_ID)
    assert set(result.column("id").to_pylist()) == {10, 20}


def test_read_at_specific_snapshot(catalog, schema):
    get_or_create_table(catalog, TABLE_ID, schema)
    write(catalog, TABLE_ID, pa.table({"id": [1], "name": ["first"]}))
    snap_id = snapshots(catalog, TABLE_ID)[0].snapshot_id
    write(catalog, TABLE_ID, pa.table({"id": [2], "name": ["second"]}))
    result = read_at(catalog, TABLE_ID, snapshot_id=snap_id)
    assert result.num_rows == 1
    assert result.column("id").to_pylist() == [1]


def test_snapshots_empty_before_write(catalog, schema):
    get_or_create_table(catalog, TABLE_ID, schema)
    assert snapshots(catalog, TABLE_ID) == []


def test_snapshots_grows_after_write(catalog, schema):
    get_or_create_table(catalog, TABLE_ID, schema)
    write(catalog, TABLE_ID, pa.table({"id": [1], "name": ["a"]}))
    assert len(snapshots(catalog, TABLE_ID)) == 1
