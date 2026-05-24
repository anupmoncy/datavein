from __future__ import annotations

import os
from typing import Any


def get_storage_config(warehouse: str) -> dict[str, Any]:
    """
    Build a PyIceberg-compatible storage-property dict for the given warehouse URI.

    For local (``file://``) warehouses the returned dict contains only the
    warehouse key.  For S3 (``s3://``) warehouses, AWS credentials are read
    from the environment variables ``AWS_REGION``, ``AWS_ACCESS_KEY_ID``,
    ``AWS_SECRET_ACCESS_KEY``, and ``AWS_SESSION_TOKEN`` (all optional — boto3
    credential-provider chain handles any that are absent).

    Args:
        warehouse: Warehouse root URI. Supported schemes: ``file://``, ``s3://``.

    Returns:
        Dict of properties suitable for passing to a PyIceberg catalog
        constructor alongside the catalog-specific properties.

    Raises:
        ValueError: If the URI scheme is not ``file://`` or ``s3://``.
    """
    if warehouse.startswith("file://"):
        return {"warehouse": warehouse}

    if warehouse.startswith("s3://"):
        config: dict[str, Any] = {"warehouse": warehouse}
        _env_map = {
            "AWS_REGION": "s3.region",
            "AWS_ACCESS_KEY_ID": "s3.access-key-id",
            "AWS_SECRET_ACCESS_KEY": "s3.secret-access-key",
            "AWS_SESSION_TOKEN": "s3.session-token",
        }
        for env_var, prop_key in _env_map.items():
            value = os.environ.get(env_var)
            if value:
                config[prop_key] = value
        return config

    scheme = warehouse.split("://", 1)[0] if "://" in warehouse else warehouse
    raise ValueError(
        f"Unsupported warehouse scheme: {scheme!r}. "
        "Supported schemes are 'file://' and 's3://'."
    )
