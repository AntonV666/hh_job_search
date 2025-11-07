import os
import csv
from datetime import datetime
import pandas as pd

def ensure_log_dir(path: str):
    os.makedirs(path, exist_ok=True)

def append_csv(log_dir: str, file_name: str, user_id: int, keywords: list[str], city: str):
    ensure_log_dir(log_dir)
    path = os.path.join(log_dir, file_name)
    is_new = not os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, delimiter=";")
        if is_new:
            writer.writerow(["datetime", "user_id", "keywords", "city"])
        writer.writerow([datetime.now().isoformat(timespec="seconds"), user_id, ", ".join(keywords), city])

def export_excel(log_dir: str, csv_name: str) -> str | None:
    path = os.path.join(log_dir, csv_name)
    if not os.path.exists(path):
        return None
    df = pd.read_csv(path, sep=";")
    xlsx_path = os.path.join(log_dir, "search_log.xlsx")
    df.to_excel(xlsx_path, index=False)
    return xlsx_path
