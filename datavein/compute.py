from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pandas as pd

_SUPPORTED_ENGINES = ("pandas", "spark")


class ComputeEngine:
    """Pluggable compute backend — pandas (zero-infra) or Spark."""

    def __init__(self, engine: str = "pandas"):
        if engine not in _SUPPORTED_ENGINES:
            raise ValueError(
                f"Unsupported engine: {engine!r}. Choose one of {_SUPPORTED_ENGINES}."
            )
        self.engine = engine
        self._spark = None

    def to_pandas(self, scan) -> "pd.DataFrame":
        return scan.to_arrow().to_pandas()

    def to_spark(self, scan):
        if self.engine != "spark":
            raise RuntimeError(
                "Engine is set to 'pandas'. Reinitialise with ComputeEngine(engine='spark') "
                "and install datavein[spark]."
            )
        if self._spark is None:
            try:
                from pyspark.sql import SparkSession
            except ImportError:
                raise ImportError("Install datavein[spark]: pip install 'datavein[spark]'")
            self._spark = SparkSession.builder.appName("datavein").getOrCreate()
        return self._spark.createDataFrame(scan.to_arrow().to_pandas())

    @classmethod
    def from_config(cls, cfg: dict) -> "ComputeEngine":
        engine = cfg.get("compute", {}).get("engine", "pandas")
        return cls(engine=engine)
