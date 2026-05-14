"""
PROJECT: Data Visualization Assistant
MODULE: data_engine/data_loader.py
ROLE: Dataset discovery and loading
"""

from pathlib import Path

import pandas as pd
from pandas.errors import EmptyDataError, ParserError


def get_dataset(data_folder="data"):
    """
    Load the latest CSV file from the data folder.

    Rules:
    - list all CSV files recursively in data_folder
    - sort alphabetically
    - choose the latest item (last in sorted list)
    - print selected file name
    """
    folder = Path(data_folder)

    if not folder.exists() or not folder.is_dir():
        raise FileNotFoundError(f"Data folder not found: {folder}")

    csv_files = sorted(folder.rglob("*.csv"), key=lambda p: p.as_posix().lower())

    if not csv_files:
        raise ValueError(f"No CSV files found in data folder: {folder}")

    selected = csv_files[-1]
    print(f"Using dataset: {selected.name}")

    try:
        df = pd.read_csv(selected)
    except EmptyDataError as exc:
        raise ValueError(f"CSV file is empty or invalid: {selected}") from exc
    except ParserError as exc:
        raise ValueError(f"CSV file appears corrupted and cannot be parsed: {selected}") from exc
    except UnicodeDecodeError as exc:
        raise ValueError(f"CSV file encoding is not supported: {selected}") from exc
    except OSError as exc:
        raise ValueError(f"Unable to read CSV file: {selected}") from exc

    if df.empty:
        raise ValueError(f"Dataset is empty after loading: {selected}")

    return df
