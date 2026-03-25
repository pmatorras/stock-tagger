import csv
import os

FIELDNAMES = ["filename", "description", "keywords", "categories", "illustration", "mature_content", "editorial"]
DEFAULT_CATEGORY = "Nature"  # adjust as needed

def append_row(csv_path: str, filename: str, caption: str, keywords: list[str], categories: str = DEFAULT_CATEGORY ):
    file_exists = os.path.exists(csv_path) and os.path.getsize(csv_path) > 10
    with open(csv_path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        if not file_exists:
            writer.writeheader()
        writer.writerow({
            "filename": os.path.basename(filename),
            "description": caption,
            "keywords": ",".join(keywords),
            "categories": categories,
            "illustration": "no",
            "mature_content": "no",
            "editorial": "no"
        })
