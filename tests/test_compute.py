import pytest
from datavein.compute import ComputeEngine


def test_default_engine_is_pandas():
    engine = ComputeEngine()
    assert engine.engine == "pandas"


def test_explicit_pandas():
    engine = ComputeEngine(engine="pandas")
    assert engine.engine == "pandas"


def test_explicit_spark():
    engine = ComputeEngine(engine="spark")
    assert engine.engine == "spark"


def test_invalid_engine_raises():
    with pytest.raises(ValueError, match="Unsupported"):
        ComputeEngine(engine="duckdb")


def test_to_spark_requires_spark_engine():
    engine = ComputeEngine(engine="pandas")
    with pytest.raises(RuntimeError, match="spark"):
        engine.to_spark(None)


def test_from_config_defaults():
    engine = ComputeEngine.from_config({})
    assert engine.engine == "pandas"


def test_from_config_spark():
    engine = ComputeEngine.from_config({"compute": {"engine": "spark"}})
    assert engine.engine == "spark"
