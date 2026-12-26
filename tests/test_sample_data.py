import duckdb


def test_sample_data_reconciliation():
    con = duckdb.connect(":memory:")

    try:
        con.execute("""
            CREATE TABLE sample_trips (
                trip_id INTEGER,
                fare_amount DOUBLE,
                trip_distance DOUBLE
            )
        """)

        con.execute("""
            INSERT INTO sample_trips VALUES
                (1, 15.50, 3.2),
                (2, 20.00, 5.1),
                (3, -5.00, 2.0),
                (4, 12.00, -1.0),
                (5, 18.75, 4.3)
        """)

        con.execute("""
            CREATE TABLE valid_trips AS
            SELECT *
            FROM sample_trips
            WHERE fare_amount >= 0
              AND trip_distance >= 0
        """)

        con.execute("""
            CREATE TABLE quarantined_trips AS
            SELECT *
            FROM sample_trips
            WHERE fare_amount < 0
               OR trip_distance < 0
        """)

        loaded = con.execute(
            "SELECT COUNT(*) FROM sample_trips"
        ).fetchone()[0]

        valid = con.execute(
            "SELECT COUNT(*) FROM valid_trips"
        ).fetchone()[0]

        quarantined = con.execute(
            "SELECT COUNT(*) FROM quarantined_trips"
        ).fetchone()[0]

        assert loaded == 5
        assert valid == 3
        assert quarantined == 2
        assert loaded == valid + quarantined

    finally:
        con.close()