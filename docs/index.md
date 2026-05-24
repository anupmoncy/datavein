# datavein — API Reference

> Open source data lakehouse on Apache Iceberg. Apache 2.0.

[![CI](https://github.com/anupmoncy/datavein/actions/workflows/test.yml/badge.svg)](https://github.com/anupmoncy/datavein/actions/workflows/test.yml)
[![PyPI](https://img.shields.io/pypi/v/datavein)](https://pypi.org/project/datavein/)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)](https://pypi.org/project/datavein/)
[![License](https://img.shields.io/badge/license-Apache%202.0-green)](https://www.apache.org/licenses/LICENSE-2.0)

---

## 1. Project Overview

datavein is a lightweight, embeddable data lakehouse library built on Apache Iceberg. It gives you a
production-ready catalog, warehouse, and table layer — with time travel, snapshot history, RBAC, an
append-only audit log, and a tag taxonomy — all without the operational overhead of a dedicated compute
cluster. The default backend is a local SQLite catalog and local filesystem warehouse, making it runnable
on a laptop with a single `pip install`. Swapping in AWS Glue, a REST catalog, PostgreSQL, or an S3
warehouse requires only a configuration change.

- **Repository:** https://github.com/anupmoncy/datavein
- **PyPI:** https://pypi.org/project/datavein/
- **License:** Apache 2.0
- **Python:** 3.9, 3.10, 3.11

---

## 2. Architecture Overview

```
┌─────────────────────────────────────────────────────┐
│  CLI  (datavein version / info / list-*)             │  ← cli.py
├─────────────────────────────────────────────────────┤
│  Governance  (RBAC · Audit · Tags)                  │  ← governance/
├─────────────────────────────────────────────────────┤
│  Compute  (pandas · PySpark)                        │  ← compute.py
├─────────────────────────────────────────────────────┤
│  Table  (CRUD · time travel · snapshots)            │  ← table.py
├─────────────────────────────────────────────────────┤
│  Catalog  (sqlite · postgres · REST · Glue)         │  ← catalog.py
├─────────────────────────────────────────────────────┤
│  Storage  (file:// · s3://)                         │  ← storage.py
├─────────────────────────────────────────────────────┤
│  Config  (datavein.toml · env vars)                 │  ← datavein.toml
└─────────────────────────────────────────────────────┘
          ↓
    Apache Iceberg  (via PyIceberg + PyArrow)
```

### Status

| Layer | Module | Status |
|-------|--------|--------|
| Config | `datavein.toml` / env vars | Implemented |
| Storage | `storage.py` | Implemented |
| Catalog | `catalog.py` | Implemented |
| Table | `table.py` | Implemented |
| Compute | `compute.py` | Implemented |
| Governance | `governance/` | Implemented |
| CLI | `cli.py` | Implemented — see [Known Issues](#10-known-issues) |

---

## 3. Installation

Clone the repository and install in editable mode:

```bash
pip install -e .
```

With optional extras:

```bash
pip install -e ".[spark]"   # PySpark compute backend (pyspark>=3.5)
pip install -e ".[s3]"      # S3 warehouse support (boto3)
pip install -e ".[all]"     # All extras
```

Core runtime dependencies installed automatically: `pyiceberg[s3fs,sql-sqlite]>=0.6.0`,
`pyarrow>=14.0`, `typer>=0.12.0`, `fastapi>=0.110.0`, `uvicorn`, `toml`, `pandas>=2.0`.

---

## 4. Configuration

### datavein.toml

Place `datavein.toml` in your project root. The CLI reads it by default; application code
passes values directly to the API functions.

```toml
[server]
port = 7420          # Reserved for the future REST API server
host = "localhost"   # Reserved for the future REST API server

[catalog]
type = "sqlite"                  # Catalog backend: sqlite | postgres | rest | glue
uri  = "sqlite:///datavein.db"   # Connection URI; syntax depends on type

[storage]
warehouse = "file:///~/datavein-data/warehouse"  # Warehouse root URI

[compute]
engine = "pandas"   # Execution backend: pandas | spark

[governance]
audit_backend = "sqlite:///audit.db"   # Reserved; AuditLog is currently in-memory
```

| Key | Type | Description |
|-----|------|-------------|
| `server.port` | integer | Port for the future REST API server |
| `server.host` | string | Host for the future REST API server |
| `catalog.type` | string | Catalog backend. One of `sqlite`, `postgres`, `rest`, `glue` |
| `catalog.uri` | string | Connection URI for the catalog (e.g. `sqlite:///catalog.db`) |
| `storage.warehouse` | string | Warehouse root URI. Supports `file://` and `s3://` |
| `compute.engine` | string | Execution backend. One of `pandas`, `spark` |
| `governance.audit_backend` | string | Reserved. `AuditLog` is currently in-memory only |

### Environment Variables

Environment variables override code arguments in `get_catalog()` and `get_storage_config()`.

| Variable | Used By | Description |
|----------|---------|-------------|
| `DATAVEIN_CATALOG_TYPE` | `get_catalog()` | Catalog backend type. One of `sqlite`, `postgres`, `rest`, `glue` |
| `DATAVEIN_CATALOG_URI` | `get_catalog()` | Catalog connection URI |
| `DATAVEIN_WAREHOUSE` | `get_catalog()` | Warehouse root URI |
| `AWS_REGION` | `get_storage_config()` | S3 region, mapped to PyIceberg `s3.region` |
| `AWS_ACCESS_KEY_ID` | `get_storage_config()` | AWS access key, mapped to `s3.access-key-id` |
| `AWS_SECRET_ACCESS_KEY` | `get_storage_config()` | AWS secret key, mapped to `s3.secret-access-key` |
| `AWS_SESSION_TOKEN` | `get_storage_config()` | AWS session token, mapped to `s3.session-token` |

All AWS variables are optional. If absent, boto3's default credential-provider chain is used.

---

## 5. catalog.py — API Reference

### `get_catalog()`

```python
from datavein.catalog import get_catalog

def get_catalog(
    catalog_type: str | None = None,
    warehouse: str | None = None,
    uri: str | None = None,
    **kwargs,
) -> pyiceberg.catalog.Catalog
```

Returns a connected PyIceberg catalog instance. Arguments not supplied are resolved from
environment variables; `catalog_type` falls back to `"sqlite"` if neither the argument nor
`DATAVEIN_CATALOG_TYPE` is set.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `catalog_type` | `str \| None` | `"sqlite"` | Catalog backend. One of `sqlite`, `postgres`, `rest`, `glue` |
| `warehouse` | `str \| None` | `None` | Warehouse root URI. Falls back to `DATAVEIN_WAREHOUSE` |
| `uri` | `str \| None` | `None` | Catalog connection URI. Falls back to `DATAVEIN_CATALOG_URI` |
| `**kwargs` | `Any` | — | Additional properties forwarded verbatim to PyIceberg's `load_catalog` |

**Returns:** A connected PyIceberg `Catalog` instance.

**Raises:** `ValueError` if `catalog_type` is not one of the supported types.

### Supported Catalog Types

| Type | PyIceberg Backend | URI Format | Notes |
|------|-------------------|------------|-------|
| `sqlite` | SQL (SQLite) | `sqlite:///path/to/catalog.db` | Zero-dependency default |
| `postgres` | SQL (PostgreSQL) | `postgresql://user:pass@host/db` | Requires PostgreSQL |
| `rest` | REST | `http://catalog-server/` | Requires a compatible REST catalog server |
| `glue` | AWS Glue | — | No URI needed; uses boto3 credentials |

### Examples

**SQLite (local development)**

```python
from datavein.catalog import get_catalog

catalog = get_catalog(
    "sqlite",
    warehouse="file:///tmp/warehouse",
    uri="sqlite:///catalog.db",
)
catalog.create_namespace("analytics")
```

**PostgreSQL**

```python
catalog = get_catalog(
    "postgres",
    warehouse="s3://my-bucket/warehouse",
    uri="postgresql://user:secret@db.example.com/iceberg",
)
```

**REST catalog**

```python
catalog = get_catalog(
    "rest",
    warehouse="s3://my-bucket/warehouse",
    uri="http://iceberg-rest.example.com/",
)
```

**AWS Glue**

```python
catalog = get_catalog(
    "glue",
    warehouse="s3://my-bucket/warehouse",
)
```

**From environment variables**

```bash
export DATAVEIN_CATALOG_TYPE=sqlite
export DATAVEIN_CATALOG_URI=sqlite:///catalog.db
export DATAVEIN_WAREHOUSE=file:///tmp/warehouse
```

```python
catalog = get_catalog()   # reads all three from env
```

---

## 6. storage.py — API Reference

### `get_storage_config()`

```python
from datavein.storage import get_storage_config

def get_storage_config(warehouse: str) -> dict[str, Any]
```

Builds a PyIceberg-compatible storage-property dict. The returned dict is designed to be
merged into the properties passed to `get_catalog()` via `**kwargs`.

| Parameter | Type | Description |
|-----------|------|-------------|
| `warehouse` | `str` | Warehouse root URI. Supported schemes: `file://`, `s3://` |

**Returns:** `dict` with at minimum a `"warehouse"` key, plus any credential keys for S3.

**Raises:** `ValueError` if the URI scheme is not `file://` or `s3://`.

### Supported Schemes

| Scheme | Credential source | Returned keys |
|--------|-------------------|---------------|
| `file://` | None required | `warehouse` |
| `s3://` | Env vars (see below) | `warehouse`, `s3.region`\*, `s3.access-key-id`\*, `s3.secret-access-key`\*, `s3.session-token`\* |

\* Only included when the corresponding environment variable is set.

### Examples

**Local filesystem**

```python
from datavein.storage import get_storage_config

cfg = get_storage_config("file:///tmp/warehouse")
# {"warehouse": "file:///tmp/warehouse"}
```

**S3 — credentials from environment**

```bash
export AWS_REGION=us-east-1
export AWS_ACCESS_KEY_ID=AKIA...
export AWS_SECRET_ACCESS_KEY=secret
```

```python
cfg = get_storage_config("s3://my-bucket/datavein")
# {
#     "warehouse": "s3://my-bucket/datavein",
#     "s3.region": "us-east-1",
#     "s3.access-key-id": "AKIA...",
#     "s3.secret-access-key": "secret",
# }
```

**Merging storage config into `get_catalog()`**

```python
from datavein.catalog import get_catalog
from datavein.storage import get_storage_config

storage = get_storage_config("s3://my-bucket/datavein")
catalog = get_catalog("glue", **storage)
```

---

## 7. table.py — API Reference

### `get_or_create_table()`

```python
from datavein.table import get_or_create_table

def get_or_create_table(
    catalog: Catalog,
    table_id: str,
    schema: Schema,
) -> Table
```

Returns the table if it already exists, otherwise creates it. The parent namespace is created
automatically if absent.

| Parameter | Type | Description |
|-----------|------|-------------|
| `catalog` | `Catalog` | A connected PyIceberg catalog instance |
| `table_id` | `str` | Fully-qualified identifier: `"namespace.table_name"` |
| `schema` | `Schema` | PyIceberg `Schema` used when the table must be created |

**Returns:** A PyIceberg `Table` instance.

---

### `write()`

```python
from datavein.table import write

def write(
    catalog: Catalog,
    table_id: str,
    df: pa.Table,
) -> None
```

Appends a PyArrow Table to an existing Iceberg table. Each call creates a new snapshot.

| Parameter | Type | Description |
|-----------|------|-------------|
| `catalog` | `Catalog` | A connected PyIceberg catalog instance |
| `table_id` | `str` | Fully-qualified table identifier |
| `df` | `pa.Table` | PyArrow Table; schema must be compatible with the Iceberg table |

---

### `read_at()`

```python
from datavein.table import read_at

def read_at(
    catalog: Catalog,
    table_id: str,
    snapshot_id: int | None = None,
) -> pa.Table
```

Reads table data as a PyArrow Table. Reads the current (latest) snapshot when `snapshot_id`
is `None`. Pass a snapshot ID to time-travel to a prior state.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `catalog` | `Catalog` | — | A connected PyIceberg catalog instance |
| `table_id` | `str` | — | Fully-qualified table identifier |
| `snapshot_id` | `int \| None` | `None` | Snapshot to read; `None` reads the current snapshot |

**Returns:** `pa.Table` containing the data at the requested snapshot.

**Time travel example**

```python
from datavein.table import read_at, snapshots, write

write(catalog, "analytics.events", batch_1)
snap_id = snapshots(catalog, "analytics.events")[0].snapshot_id

write(catalog, "analytics.events", batch_2)

# Current state — both batches
current = read_at(catalog, "analytics.events")

# Historical state — only batch_1
historical = read_at(catalog, "analytics.events", snapshot_id=snap_id)
```

---

### `snapshots()`

```python
from datavein.table import snapshots

def snapshots(
    catalog: Catalog,
    table_id: str,
) -> list[Snapshot]
```

Lists all snapshots for a table in chronological order (oldest first).

| Parameter | Type | Description |
|-----------|------|-------------|
| `catalog` | `Catalog` | A connected PyIceberg catalog instance |
| `table_id` | `str` | Fully-qualified table identifier |

**Returns:** `list` of PyIceberg `Snapshot` objects. Empty list if no data has been written.
Each `Snapshot` exposes `.snapshot_id` (int) and `.timestamp_ms` (int), among other fields.

---

### End-to-End Example

```python
import pyarrow as pa
from pyiceberg.schema import Schema
from pyiceberg.types import LongType, NestedField, StringType

from datavein.catalog import get_catalog
from datavein.table import get_or_create_table, read_at, snapshots, write

# 1. Connect to a local SQLite catalog
catalog = get_catalog(
    "sqlite",
    warehouse="file:///tmp/datavein-warehouse",
    uri="sqlite:///datavein.db",
)

# 2. Define schema and get-or-create the table
schema = Schema(
    NestedField(1, "id", LongType(), required=False),
    NestedField(2, "event", StringType(), required=False),
)
get_or_create_table(catalog, "analytics.events", schema)

# 3. Write first batch — creates snapshot 1
write(
    catalog,
    "analytics.events",
    pa.table({"id": [1, 2], "event": ["login", "click"]}),
)
snap1_id = snapshots(catalog, "analytics.events")[0].snapshot_id

# 4. Write second batch — creates snapshot 2
write(
    catalog,
    "analytics.events",
    pa.table({"id": [3], "event": ["logout"]}),
)

# 5. Read current state — all three rows
current = read_at(catalog, "analytics.events")
print(current.num_rows)   # 3

# 6. Time travel to snapshot 1 — only the first two rows
historical = read_at(catalog, "analytics.events", snapshot_id=snap1_id)
print(historical.num_rows)   # 2

# 7. Inspect all snapshots
for snap in snapshots(catalog, "analytics.events"):
    print(snap.snapshot_id, snap.timestamp_ms)
```

---

## 8. Project Structure

```
datavein/
├── datavein/
│   ├── __init__.py              — Package version (0.1.0) and author
│   ├── catalog.py               — get_catalog() factory: sqlite, postgres, rest, glue
│   ├── cli.py                   — Typer CLI: version, info, list-tables, list-namespaces
│   ├── compute.py               — ComputeEngine: pandas and PySpark execution backends
│   ├── storage.py               — get_storage_config(): file:// and s3:// warehouse configs
│   ├── table.py                 — get_or_create_table(), write(), read_at(), snapshots()
│   └── governance/
│       ├── __init__.py          — Package marker
│       ├── audit.py             — AuditLog: append-only in-memory event log
│       ├── rbac.py              — RBACPolicy: role definitions and principal assignments
│       └── tags.py              — TagManager: tag taxonomy for tables and namespaces
├── tests/
│   ├── __init__.py              — Package marker
│   ├── test_catalog.py          — Integration tests for get_catalog()
│   ├── test_compute.py          — Unit tests for ComputeEngine
│   └── test_table.py            — Integration tests for table CRUD and time travel
├── examples/
│   └── quickstart.py            — Runnable demo of the governance layer (RBAC, audit, tags)
├── docs/
│   └── index.md                 — This file
├── .github/
│   ├── PULL_REQUEST_TEMPLATE.md — PR checklist
│   └── workflows/
│       ├── test.yml             — CI matrix: Python 3.9 / 3.10 / 3.11 on ubuntu-latest
│       └── publish.yml          — PyPI publish triggered on vX.Y.Z tags
├── CHANGELOG.md                 — Version history (Keep a Changelog format)
├── CONTRIBUTING.md              — Branch rules, commit convention, PR process
├── README.md                    — Project overview and quick reference
├── datavein.toml                — Default runtime configuration
└── pyproject.toml               — Build system (hatchling), dependencies, hatch scripts
```

---

## 9. Development

### Branch Strategy

```
feature/*  →  develop  →  release/v*  →  main
```

| Branch | Rule |
|--------|------|
| `main` | Published releases only. Tagged `vX.Y.Z`. Never commit directly |
| `develop` | Integration branch. CI must be green before merging |
| `release/v*` | RC stabilisation — bug fixes only, no new features |
| `feature/*` | Cut from `develop`, merge back to `develop` via PR |

### Conventional Commits

All commit messages follow the [Conventional Commits](https://www.conventionalcommits.org/) format:

```
<type>(<optional scope>): <short description in lowercase>
```

| Type | When to use |
|------|-------------|
| `feat` | New feature visible to users |
| `fix` | Bug fix |
| `chore` | Build, tooling, dependency updates |
| `docs` | Documentation only |
| `test` | Adding or updating tests |
| `refactor` | Code change that neither fixes a bug nor adds a feature |

Examples:

```
feat(catalog): add AWS Glue catalog backend
fix(cli): handle missing datavein.toml gracefully
docs: api reference for catalog, storage, table
test(table): add time-travel snapshot coverage
```

### Running Tests

```bash
# Install hatch if needed
pip install hatch

# Run the full test suite
hatch run test

# Stop on first failure
hatch run test -- -x

# Run a single file
hatch run test -- tests/test_table.py
```

The test matrix runs Python 3.9, 3.10, and 3.11 in CI. Tests use a temporary SQLite catalog
and local filesystem warehouse — no external services required.

### Running the Manual Example

```bash
python examples/quickstart.py
```

Demonstrates `RBACPolicy`, `AuditLog`, and `TagManager` with printed output. No catalog or
warehouse setup required.

---

## 10. Known Issues

### `cli.py` — broken import at runtime

`cli.py` still imports `DataveinCatalog` from `catalog.py`, which was replaced by `get_catalog()`
in the core implementation. Invoking any `list-tables` or `list-namespaces` CLI command will
raise an `ImportError` at runtime.

The `datavein version` and `datavein info` commands are unaffected because they do not import
from `catalog.py`.

**Fix:** Update `cli.py` to call `get_catalog()` directly. Scheduled for the next prompt.
