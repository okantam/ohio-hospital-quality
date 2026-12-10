"""Load the latest raw CSV for each dataset into DuckDB, all columns as text."""
from pathlib import Path
import duckdb
from extract import DATASETS        # reuse the list from extract.py

RAW_DIR = Path("data/raw")
DB_FILE = "warehouse.duckdb"


def latest_file(name):
    """Return the newest saved file for a dataset, e.g. hcahps_2026-10-19.csv."""
    files = sorted(RAW_DIR.glob(f"{name}_*.csv"))
    if not files:
        raise FileNotFoundError(f"No raw file for {name}. Run extract.py first.")
    return files[-1]


if __name__ == "__main__":
    con = duckdb.connect(DB_FILE)
    con.execute("CREATE SCHEMA IF NOT EXISTS raw")

    for name in DATASETS.values():
        f = latest_file(name)
        release = f.stem.removeprefix(f"{name}_")    # the date part of the file name
        con.execute(f"""
            CREATE OR REPLACE TABLE raw.{name} AS
            SELECT *,
                   '{release}' AS cms_release,
                   '{f.name}'  AS source_file
            FROM read_csv('{f}', all_varchar = true, normalize_names = true)
        """)
        n = con.execute(f"SELECT COUNT(*) FROM raw.{name}").fetchone()[0]
        print(f"raw.{name}: {n} rows (release {release})")

    con.close()