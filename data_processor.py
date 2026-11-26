import os
from pathlib import Path
import subprocess
import sys
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "weather_data.csv"
COLUMNS = [
    "city",
    "temperature",
    "humidity",
    "wind_speed",
    "weather_condition",
    "timestamp",
]

SAMPLE_RECORDS = [
    {
        "city": "London, GB (Sample)",
        "temperature": 14.2,
        "humidity": 72,
        "wind_speed": 15.6,
        "weather_condition": "Partly cloudy",
        "timestamp": "2026-11-26 09:00:00",
    },
    {
        "city": "New York, US (Sample)",
        "temperature": 11.8,
        "humidity": 61,
        "wind_speed": 18.4,
        "weather_condition": "Mainly clear",
        "timestamp": "2026-11-26 09:05:00",
    },
    {
        "city": "Tokyo, JP (Sample)",
        "temperature": 17.5,
        "humidity": 54,
        "wind_speed": 11.2,
        "weather_condition": "Clear sky",
        "timestamp": "2026-11-26 09:10:00",
    },
    {
        "city": "Cairo, EG (Sample)",
        "temperature": 24.3,
        "humidity": 42,
        "wind_speed": 14.0,
        "weather_condition": "Clear sky",
        "timestamp": "2026-11-26 09:15:00",
    },
    {
        "city": "Sydney, AU (Sample)",
        "temperature": 22.1,
        "humidity": 65,
        "wind_speed": 19.8,
        "weather_condition": "Slight rain",
        "timestamp": "2026-11-26 09:20:00",
    },
]


def ensure_csv_exists(csv_path=DATA_FILE):
    """Create the CSV file with headers if it does not exist or is empty."""
    path = Path(csv_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.stat().st_size == 0:
        pd.DataFrame(columns=COLUMNS).to_csv(path, index=False)


def load_records(csv_path=DATA_FILE):
    """Load saved weather records from CSV into a Pandas DataFrame."""
    ensure_csv_exists(csv_path)
    df = pd.read_csv(csv_path)
    for col in COLUMNS:
        if col not in df.columns:
            df[col] = ""
    return df[COLUMNS]


def save_record(record, csv_path=DATA_FILE):
    """Append a single weather record to the CSV file and return the updated DataFrame."""
    df = load_records(csv_path)
    new_row = pd.DataFrame([record], columns=COLUMNS)
    updated_df = new_row if df.empty else pd.concat([df, new_row], ignore_index=True)
    updated_df.to_csv(csv_path, index=False)
    return updated_df


def export_records(destination_path, csv_path=DATA_FILE):
    """Export saved weather records to a chosen CSV file path."""
    df = load_records(csv_path)
    df.to_csv(destination_path, index=False)


def open_csv_file(csv_path=DATA_FILE):
    """Open the CSV file in the system default application."""
    path = Path(csv_path)
    ensure_csv_exists(path)
    if sys.platform.startswith("win"):
        os.startfile(path)
    elif sys.platform == "darwin":
        subprocess.run(["open", str(path)], check=True)
    else:
        subprocess.run(["xdg-open", str(path)], check=True)


def add_sample_records(csv_path=DATA_FILE):
    """Append clearly labeled sample records for demonstration and screenshots."""
    df = load_records(csv_path)
    sample_df = pd.DataFrame(SAMPLE_RECORDS, columns=COLUMNS)
    updated_df = sample_df if df.empty else pd.concat([df, sample_df], ignore_index=True)
    updated_df.to_csv(csv_path, index=False)
    return updated_df
