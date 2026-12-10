"""Download CMS hospital datasets to data/raw/."""
from pathlib import Path
import requests
import pandas as pd

# The CMS dataset ID never changes, even when the file does
DATASET_ID = "xubh-q36u"   # Hospital General Information
METASTORE = "https://data.cms.gov/provider-data/api/1/metastore/schemas/dataset/items/{}"
RAW_DIR = Path("data/raw")


def get_dataset_info(dataset_id):
    """Ask CMS for the dataset's details and return the title, date, and download link."""
    response = requests.get(METASTORE.format(dataset_id), timeout=60)
    response.raise_for_status()          # stop with an error if the request failed
    info = response.json()
    return {
        "title": info["title"],
        "modified": info["modified"],
        "url": info["distribution"][0]["downloadURL"],
    }


def download(dataset_id):
    info = get_dataset_info(dataset_id)
    out_file = RAW_DIR / f"{dataset_id}_{info['modified']}.csv"

    print(f"Downloading {info['title']} (modified {info['modified']})")
    response = requests.get(info["url"], timeout=300)
    response.raise_for_status()
    out_file.write_bytes(response.content)

    # First quality check: read it back and count rows
    df = pd.read_csv(out_file, dtype=str)   # dtype=str keeps "Not Available" from breaking anything
    print(f"Saved {out_file}: {len(df)} rows, {len(df.columns)} columns")


if __name__ == "__main__":
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    download(DATASET_ID)