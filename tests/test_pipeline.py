from pathlib import Path

import duckdb
import pytest


PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "clean" / "taxi.duckdb"


@pytest.fixture(scope="module")
def connection():
    if not DB_PATH.exists():
        pytest.skip("Local DuckDB database not available")

    con = duckdb.connect(str(DB_PATH), read_only=True)

    try:
        yield con
    finally:
        con.close()


def test_required_tables_exist(connection):
    tables = {
        row[0]
        for row in connection.execute(
            """
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'main'
            """
        ).fetchall()
    }

    required = {
        "taxi_trips",
        "valid_trips",
        "quarantined_trips",
        "taxi_zones",
    }

    assert required.issubset(tables)


def test_reconciliation(connection):
    loaded = connection.execute(
        "SELECT COUNT(*) FROM taxi_trips"
    ).fetchone()[0]

    valid = connection.execute(
        "SELECT COUNT(*) FROM valid_trips"
    ).fetchone()[0]

    quarantined = connection.execute(
        "SELECT COUNT(*) FROM quarantined_trips"
    ).fetchone()[0]

    assert loaded == valid + quarantined


def test_no_duplicate_source_rows(connection):
    result = connection.execute(
        """
        SELECT COUNT(*) - COUNT(DISTINCT (source_month, source_row))
        FROM taxi_trips
        """
    ).fetchone()[0]

    assert result == 0


def test_valid_trips_have_positive_duration(connection):
    invalid = connection.execute(
        """
        SELECT COUNT(*)
        FROM valid_trips
        WHERE tpep_pickup_datetime IS NULL
           OR tpep_dropoff_datetime IS NULL
           OR tpep_dropoff_datetime <= tpep_pickup_datetime
        """
    ).fetchone()[0]

    assert invalid == 0


def test_quarantined_records_have_reasons(connection):
    missing = connection.execute(
        """
        SELECT COUNT(*)
        FROM quarantined_trips
        WHERE quarantine_reason IS NULL
        """
    ).fetchone()[0]

    assert missing == 0