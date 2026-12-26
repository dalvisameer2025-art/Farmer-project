from pathlib import Path
import duckdb

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "clean" / "taxi.duckdb"

if not DB_PATH.is_file():
    raise FileNotFoundError(
        f"Database not found: {DB_PATH}. Run ingestion first."
    )

con = duckdb.connect(str(DB_PATH))

try:
    # Confirm that the expected table and columns exist.
    columns = {
        row[1]
        for row in con.execute(
            "PRAGMA table_info('taxi_trips')"
        ).fetchall()
    }

    required = {
        "tpep_pickup_datetime",
        "tpep_dropoff_datetime",
        "fare_amount",
        "trip_distance",
        "passenger_count",
    }

    missing = required - columns

    if missing:
        raise ValueError(
            f"Missing required columns: {sorted(missing)}"
        )

    # Define validation rules once.
    invalid_conditions = """
        tpep_pickup_datetime IS NULL
        OR tpep_dropoff_datetime IS NULL
        OR tpep_dropoff_datetime <= tpep_pickup_datetime
        OR fare_amount IS NULL
        OR fare_amount < 0
        OR trip_distance IS NULL
        OR trip_distance < 0
        OR (
            passenger_count IS NOT NULL
            AND (
                passenger_count < 0
                OR passenger_count > 8
            )
        )
    """

    con.execute("BEGIN TRANSACTION")

    try:
        # Recreate validation outputs on each run.
        con.execute(
            f"""
            CREATE OR REPLACE TABLE valid_trips AS
            SELECT *
            FROM taxi_trips
            WHERE NOT ({invalid_conditions})
            """
        )

        con.execute(
            f"""
            CREATE OR REPLACE TABLE quarantined_trips AS
            SELECT
                *,
                CASE
                    WHEN tpep_pickup_datetime IS NULL
                        THEN 'Missing pickup timestamp'
                    WHEN tpep_dropoff_datetime IS NULL
                        THEN 'Missing dropoff timestamp'
                    WHEN tpep_dropoff_datetime <= tpep_pickup_datetime
                        THEN 'Invalid trip duration'
                    WHEN fare_amount IS NULL OR fare_amount < 0
                        THEN 'Invalid fare'
                    WHEN trip_distance IS NULL OR trip_distance < 0
                        THEN 'Invalid distance'
                    WHEN passenger_count IS NOT NULL
                         AND (
                             passenger_count < 0
                             OR passenger_count > 8
                         )
                        THEN 'Invalid passenger count'
                    ELSE 'Other validation failure'
                END AS quarantine_reason
            FROM taxi_trips
            WHERE {invalid_conditions}
            """
        )

        loaded = con.execute(
            "SELECT COUNT(*) FROM taxi_trips"
        ).fetchone()[0]

        valid = con.execute(
            "SELECT COUNT(*) FROM valid_trips"
        ).fetchone()[0]

        quarantined = con.execute(
            "SELECT COUNT(*) FROM quarantined_trips"
        ).fetchone()[0]

        if loaded != valid + quarantined:
            raise ValueError(
                "Reconciliation failed: "
                "loaded != valid + quarantined"
            )

        con.execute("COMMIT")

    except Exception:
        con.execute("ROLLBACK")
        raise

    print(f"Total loaded: {loaded:,}")
    print(f"Valid records: {valid:,}")
    print(f"Quarantined records: {quarantined:,}")
    print("Reconciliation: PASSED")
    print("Validation completed successfully.")

    if quarantined:
        print("\nQuarantine reasons:")

        results = con.execute(
            """
            SELECT quarantine_reason, COUNT(*) AS records
            FROM quarantined_trips
            GROUP BY quarantine_reason
            ORDER BY records DESC
            """
        ).fetchall()

        for reason, count in results:
            print(f"  {reason}: {count:,}")

finally:
    con.close()