# Changelog

All notable changes to datavein are documented here.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).
Versioning follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-05-24

### Added
- `catalog` — `DataveinCatalog` wrapping PyIceberg (SQLite default backend)
- `storage` — `StorageBackend` for local and S3 warehouses
- `table` — `DataveinTable` with scan, Arrow, and pandas output
- `compute` — `ComputeEngine` with pandas and PySpark backends
- `cli` — Typer CLI: `version`, `info`, `list-tables`, `list-namespaces`
- `governance` — `RBACPolicy`, `AuditLog`, `TagManager`
- `datavein.toml` default configuration
- GitHub Actions CI matrix (Python 3.9 / 3.10 / 3.11)
- GitHub Actions PyPI publish on `v*` tag
- PR template and conventional-commit contribution guide
