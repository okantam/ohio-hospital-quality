"""Download CMS hospital datasets to data/raw/ and log each run."""
from pathlib import Path
from datetime import datetime, timezone          # NEW: for timestamps
import csv                                        # NEW: for writing the log
import requests
import pandas as pd

# NEW: all five datasets. Left side = CMS ID, right side = our short name
DATASETS = {
    "xubh-q36u": "hospital_general_info",
    "yv7e-xc69": "timely_effective_care",
    "ynj2-r877": "complications_deaths",
    "632h-zaca": "unplanned_visits",
    "dgck-syfz": "hcahps",
}
METASTORE = "https://data.cms.gov/provider-data/api/1/metastore/schemas/dataset/items/{}"
RAW_DIR = Path("data/raw")
LOG_FILE = Path("logs/extract_log.csv")          # NEW


def get_dataset_info(dataset_id):
    """Ask CMS for the dataset's details and return the title, date, and download link."""
    response = requests.get(METASTORE.format(dataset_id), timeout=60)
    response.raise_for_status()
    info = response.json()
    return {
        "title": info["title"],
        "modified": info["modified"],
        "url": info["distribution"][0]["downloadURL"],
    }


def log_run(row):                                 # NEW: whole function
    """Add one row to the log file, writing the header the first time."""
    is_new_file = not LOG_FILE.exists()
    with LOG_FILE.open("a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=row.keys())
        if is_new_file:
            writer.writeheader()
        writer.writerow(row)


def download(dataset_id, name):
    info = get_dataset_info(dataset_id)
    out_file = RAW_DIR / f"{name}_{info['modified']}.csv"   # NEW: readable name

    if out_file.exists():                                    # NEW: skip if we have it
        print(f"Skipping {name}: release {info['modified']} already saved")
        status = "skipped"
    else:
        print(f"Downloading {info['title']} (modified {info['modified']})")
        response = requests.get(info["url"], timeout=300)
        response.raise_for_status()
        out_file.write_bytes(response.content)
        status = "downloaded"

    df = pd.read_csv(out_file, dtype=str)
    print(f"  {out_file}: {len(df)} rows, {len(df.columns)} columns")

    log_run({                                                # NEW
        "run_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "dataset_id": dataset_id,
        "name": name,
        "cms_modified": info["modified"],
        "status": status,
        "rows": len(df),
        "columns": len(df.columns),
        "file": str(out_file),
    })


if __name__ == "__main__":
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)       # NEW: make logs/
    for dataset_id, name in DATASETS.items():                # NEW: loop
        download(dataset_id, name)