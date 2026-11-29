"""Bounded DuckDB scans of the current link's local building Parquet files."""
import os
from pathlib import Path


def configure_building_connection(connection):
    memory_mb = int(os.getenv("FEATURES_BUILDING_MEMORY_MB", "256"))
    threads = int(os.getenv("FEATURES_BUILDING_THREADS", "2"))
    if memory_mb < 1 or threads < 1:
        raise ValueError("Building query memory and thread limits must be positive")
    connection.execute(f"SET memory_limit = '{memory_mb}MB'")
    connection.execute(f"SET threads = {threads}")


def use_building_parquets(connection, files):
    """Replace the link's source view, without copying tile rows into a table.

    Existing Fresnel queries keep their bounding-box and geometry predicates.
    DuckDB can push coordinate predicates into the Parquet reader. Only selected
    rows are fetched into the link dataframe; prior link tiles do not accumulate.
    """
    paths = sorted({str(Path(file)) for file in files})
    for file in paths:
        if not Path(file).is_file():
            raise FileNotFoundError(f"Building tile not found: {file}")
    if not paths:
        connection.execute("DROP VIEW IF EXISTS buildings")
        return False
    # DuckDB does not accept prepared parameters in CREATE VIEW. Quote literals,
    # including apostrophes in local paths, before constructing the view SQL.
    literals = ", ".join("'" + file.replace("'", "''") + "'" for file in paths)
    connection.execute(
        f"CREATE OR REPLACE VIEW buildings AS "
        f"SELECT * FROM read_parquet([{literals}], union_by_name=True)"
    )
    return True
