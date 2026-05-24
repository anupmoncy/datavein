from __future__ import annotations

from typing import Any, List, Optional

import pyarrow as pa


def get_or_create_table(catalog: Any, table_id: str, schema: Any) -> Any:
    """
    Return an existing Iceberg table or create it if it does not yet exist.

    The parent namespace is created automatically when the table must be
    created and the namespace is not already present.

    Args:
        catalog: A connected PyIceberg catalog instance.
        table_id: Fully-qualified table identifier in ``'namespace.table'`` form.
        schema: PyIceberg ``Schema`` used when the table must be created.

    Returns:
        A PyIceberg ``Table`` instance.
    """
    from pyiceberg.exceptions import NamespaceAlreadyExistsError, NoSuchTableError

    try:
        return catalog.load_table(table_id)
    except NoSuchTableError:
        pass

    namespace = table_id.rsplit(".", 1)[0]
    try:
        catalog.create_namespace(namespace)
    except NamespaceAlreadyExistsError:
        pass

    return catalog.create_table(table_id, schema=schema)


def write(catalog: Any, table_id: str, df: pa.Table) -> None:
    """
    Append a PyArrow Table to an existing Iceberg table.

    Args:
        catalog: A connected PyIceberg catalog instance.
        table_id: Fully-qualified table identifier.
        df: PyArrow ``Table`` whose schema must be compatible with the target
            Iceberg table.
    """
    table = catalog.load_table(table_id)
    table.append(df)


def read_at(
    catalog: Any,
    table_id: str,
    snapshot_id: Optional[int] = None,
) -> pa.Table:
    """
    Read an Iceberg table as a PyArrow Table.

    Args:
        catalog: A connected PyIceberg catalog instance.
        table_id: Fully-qualified table identifier.
        snapshot_id: If provided, reads data at that specific snapshot instead
            of the current (latest) snapshot.

    Returns:
        PyArrow ``Table`` containing the data at the requested snapshot.
    """
    table = catalog.load_table(table_id)
    scan_kwargs: dict = {}
    if snapshot_id is not None:
        scan_kwargs["snapshot_id"] = snapshot_id
    return table.scan(**scan_kwargs).to_arrow()


def snapshots(catalog: Any, table_id: str) -> List[Any]:
    """
    List all snapshots for an Iceberg table in chronological order.

    Args:
        catalog: A connected PyIceberg catalog instance.
        table_id: Fully-qualified table identifier.

    Returns:
        List of PyIceberg ``Snapshot`` objects, oldest first.
    """
    table = catalog.load_table(table_id)
    return list(table.metadata.snapshots)
