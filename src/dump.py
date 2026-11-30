"""Сохранение дампа памяти в формате CSV."""
import csv
from pathlib import Path

from src.errors import VmError

HEADER = ("address", "value")


def write_dump(path, rows):
    """Записать пары (адрес, значение) в CSV-файл."""
    try:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="") as out:
            writer = csv.writer(out, lineterminator="\n")
            writer.writerow(HEADER)
            writer.writerows(rows)
    except OSError as error:
        raise VmError(f"не удалось записать {path}: {error}") from error