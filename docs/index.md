# datavein Documentation

> Open source data ecosystem built on Apache Iceberg.

## Overview

datavein is a lightweight, embeddable data lakehouse stack.

| Module | Class | Purpose |
|--------|-------|---------|
| `catalog` | `DataveinCatalog` | Manage Iceberg table registrations (SQLite, Glue, Hive) |
| `storage` | `StorageBackend` | Warehouse I/O — local filesystem and S3 |
| `table` | `DataveinTable` | Table operations — scan, read, schema inspection |
| `compute` | `ComputeEngine` | Pluggable backends — pandas and PySpark |
| `governance.rbac` | `RBACPolicy` | Role-based access control |
| `governance.audit` | `AuditLog` | Append-only audit trail |
| `governance.tags` | `TagManager` | Tag taxonomy for resources |
| `cli` | `app` | `datavein` command-line interface |

## Installation

```bash
pip install datavein
pip install "datavein[s3]"      # S3 warehouse support
pip install "datavein[spark]"   # PySpark compute backend
pip install "datavein[all]"     # All extras
```

## Configuration — datavein.toml

```toml
[server]
port = 7420
host = "localhost"

[catalog]
type = "sqlite"
uri  = "sqlite:///datavein.db"

[storage]
warehouse = "file:///~/datavein-data/warehouse"

[compute]
engine = "pandas"

[governance]
audit_backend = "sqlite:///audit.db"
```

## Quick start

```python
from datavein.catalog import DataveinCatalog
from datavein.table import DataveinTable
from datavein.compute import ComputeEngine

catalog = DataveinCatalog(uri="sqlite:///datavein.db").connect()
catalog.create_namespace("analytics")

tbl = DataveinTable(namespace="analytics", name="events", catalog=catalog)
tbl.load()

engine = ComputeEngine(engine="pandas")
df = engine.to_pandas(tbl.scan())
```

## CLI

```
datavein --help
datavein version
datavein info
datavein list-namespaces
datavein list-tables default
```

## Merge flow

```
feature/* → develop → release/v* → main
```

See [CONTRIBUTING.md](../CONTRIBUTING.md) for the full branching and commit convention.
