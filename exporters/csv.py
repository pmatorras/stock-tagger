import csv
import os

FIELDNAMES = ["filename", "description", "keywords", "categories"]
DEFAULT_CATEGORY = "Travel"  # adjust as needed

def append_row(csv_path: str, filename: str, caption: str, keywords: list[str]):
    file_exists = os.path.exists(csv_path)
    with open(csv_path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        if not file_exists:
            writer.writeheader()
        writer.writerow({
            "filename": os.path.basename(filename),
            "description": caption,
            "keywords": ",".join(keywords),
            "categories": DEFAULT_CATEGORY
        })
