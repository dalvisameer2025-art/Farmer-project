from pathlib import Path
import duckdb

# Locate the project directory
PROJECT_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = PROJECT_DIR / "data" / "raw"
DB_PATH = PROJECT_DIR / "data" / "clean" / "taxi.duckdb"

# Find all monthly yellow taxi Parquet files
parquet_files = sorted(RAW_DIR.glob("yellow_tripdata_*.parquet"))

if not parquet_files:
    raise FileNotFoundError("No yellow taxi Parquet files found.")

DB_PATH.parent.mkdir(parents=True, exist_ok=True)

con = duckdb.connect(str(DB_PATH))

try:
    # Create a table for the taxi zone lookup
    zone_file = RAW_DIR / "taxi_zone_lookup.csv"

    if not zone_file.exists():
        raise FileNotFoundError("Taxi zone lookup CSV not found.")

    con.execute(
        "CREATE OR REPLACE TABLE taxi_zones AS "
        "SELECT * FROM read_csv_auto(?)",
        [str(zone_file)]
    )

    # Each monthly file is replaced, not appended.
    # This prevents duplicate rows when rerunning ingestion.
    for parquet_file in parquet_files:
        month = parquet_file.stem.replace("yellow_tripdata_", "")

        print(f"Processing month: {month}")

        con.execute(
            "CREATE TABLE IF NOT EXISTS taxi_trips "
            "(source_month VARCHAR, source_row BIGINT)"
        )

        # Remove previously loaded rows for this month.
        con.execute("BEGIN TRANSACTION")

        try:
            con.execute(
                "DELETE FROM taxi_trips WHERE source_month = ?",
                [month]
            )

            # Initialize the full schema from the first Parquet file.
            columns = [
                row[0]
                for row in con.execute(
                    "DESCRIBE SELECT * FROM read_parquet(?)",
                    [str(parquet_file)]
                ).fetchall()
            ]

            if len(columns) == 0:
                raise ValueError("Parquet file has no columns.")

            # Build a new table with the actual taxi columns.
            if len(con.execute(
                "PRAGMA table_info('taxi_trips')"
            ).fetchall()) == 2:

                con.execute(
                    "DROP TABLE taxi_trips"
                )

                con.execute(
                    """
                    CREATE TABLE taxi_trips AS
                    SELECT
                        CAST(? AS VARCHAR) AS source_month,
                        ROW_NUMBER() OVER () AS source_row,
                        *
                    FROM read_parquet(?)
                    """,
                    [month, str(parquet_file)]
                )

            else:
                con.execute(
                    """
                    INSERT INTO taxi_trips BY NAME
                    SELECT
                        CAST(? AS VARCHAR) AS source_month,
                        ROW_NUMBER() OVER () AS source_row,
                        *
                    FROM read_parquet(?)
                    """,
                    [month, str(parquet_file)]
                )

            con.execute("COMMIT")

        except Exception:
            con.execute("ROLLBACK")
            raise

    count = con.execute(
        "SELECT COUNT(*) FROM taxi_trips"
    ).fetchone()[0]

    print(f"Total taxi records loaded: {count:,}")
    print("Ingestion completed successfully.")

finally:
    con.close()