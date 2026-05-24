from __future__ import annotations

import os
from typing import Any, Optional

_SUPPORTED_TYPES = ("sqlite", "postgres", "rest", "glue")


def get_catalog(
    catalog_type: Optional[str] = None,
    warehouse: Optional[str] = None,
    uri: Optional[str] = None,
    **kwargs: Any,
) -> Any:
    """
    Factory that returns a connected PyIceberg catalog instance.

    Reads DATAVEIN_CATALOG_TYPE, DATAVEIN_WAREHOUSE, and DATAVEIN_CATALOG_URI
    from the environment when the corresponding arguments are not supplied.

    Args:
        catalog_type: Backend type — one of 'sqlite', 'postgres', 'rest', 'glue'.
            Defaults to the DATAVEIN_CATALOG_TYPE env var, then 'sqlite'.
        warehouse: Warehouse root URI (e.g. 'file:///path' or 's3://bucket/prefix').
            Defaults to the DATAVEIN_WAREHOUSE env var.
        uri: Catalog connection URI (e.g. 'sqlite:///catalog.db').
            Defaults to the DATAVEIN_CATALOG_URI env var.
        **kwargs: Additional properties forwarded verbatim to PyIceberg's
            ``load_catalog``.

    Returns:
        A connected PyIceberg catalog instance.

    Raises:
        ValueError: If *catalog_type* is not one of the supported types.
    """
    from pyiceberg.catalog import load_catalog

    catalog_type = catalog_type or os.environ.get("DATAVEIN_CATALOG_TYPE", "sqlite")
    warehouse = warehouse or os.environ.get("DATAVEIN_WAREHOUSE")
    uri = uri or os.environ.get("DATAVEIN_CATALOG_URI")

    if catalog_type not in _SUPPORTED_TYPES:
        raise ValueError(
            f"Unsupported catalog type: {catalog_type!r}. "
            f"Choose one of {_SUPPORTED_TYPES}."
        )

    props: dict = {**kwargs}

    if warehouse:
        props["warehouse"] = warehouse

    if catalog_type in ("sqlite", "postgres"):
        if uri:
            props["uri"] = uri
        elif catalog_type == "sqlite" and "uri" not in props:
            props["uri"] = "sqlite:///datavein.db"
    elif catalog_type == "rest":
        props["type"] = "rest"
        if uri:
            props["uri"] = uri
    elif catalog_type == "glue":
        props["type"] = "glue"

    return load_catalog("datavein", **props)
