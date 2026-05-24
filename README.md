# datavein

> Open source data ecosystem on Apache Iceberg. Apache 2.0.

[![CI](https://github.com/anupmoncy/datavein/actions/workflows/test.yml/badge.svg)](https://github.com/anupmoncy/datavein/actions/workflows/test.yml)
[![PyPI](https://img.shields.io/pypi/v/datavein)](https://pypi.org/project/datavein/)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)](https://pypi.org/project/datavein/)
[![License](https://img.shields.io/badge/license-Apache%202.0-green)](https://www.apache.org/licenses/LICENSE-2.0)

datavein gives you a production-ready data lakehouse on Apache Iceberg without the
operational overhead of a dedicated compute cluster.

## Features

- **Catalog** — SQLite, AWS Glue, Hive Metastore back-ends via PyIceberg
- **Storage** — local filesystem and S3 warehouses
- **Compute** — pandas (zero-infra) and PySpark execution backends
- **Governance** — RBAC, append-only audit log, tag taxonomy
- **CLI** — `datavein` entry-point with `version`, `info`, `list-tables`, `list-namespaces`

## Install

```bash
pip install datavein
```

Optional extras:

```bash
pip install "datavein[s3]"      # S3 warehouse support (boto3, s3fs)
pip install "datavein[spark]"   # PySpark compute backend
pip install "datavein[all]"     # All extras
```

## Quick start

```python
from datavein.catalog import DataveinCatalog
from datavein.table import DataveinTable
from datavein.compute import ComputeEngine

catalog = DataveinCatalog(uri="sqlite:///datavein.db").connect()
catalog.create_namespace("analytics")

tbl = DataveinTable(namespace="analytics", name="events", catalog=catalog).load()
engine = ComputeEngine()
df = engine.to_pandas(tbl.scan())
```

## CLI

```
datavein version
datavein info
datavein list-namespaces
datavein list-tables default
```

## Merge flow

```
feature/* → develop → release/v* → main
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0)
