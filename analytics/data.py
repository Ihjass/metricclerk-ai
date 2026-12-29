"""Allowlisted dataset loading; never expose addresses or IDs to the planner."""
from pathlib import Path
import csv
import pandas as pd

# Only these course-dataset fields are accepted. Names are exact.
CATEGORICAL = (
    "city_name", "weather_conditions", "road_traffic_density",
    "type_of_order", "type_of_vehicle", "day_of_week", "weekend_flag",
    "festival", "is_holiday",
)
NUMERIC = (
    "time_taken_in_mins", "distance", "delivery_person_ratings",
    "vehicle_condition", "multiple_deliveries", "hour_of_order", "month_ordered",
)
ALLOWED = frozenset(CATEGORICAL + NUMERIC)
MAX_BYTES = 150 * 1024 * 1024
MAX_ROWS = 300_000


def load_data(path: Path) -> pd.DataFrame:
    path = Path(path)
    if not path.is_file() or path.suffix.lower() != ".csv":
        raise ValueError("Supply an existing CSV file.")
    if path.stat().st_size > MAX_BYTES:
        raise ValueError("CSV exceeds the 150 MiB demo limit.")
    with path.open(encoding="utf-8-sig", newline="") as handle:
        header = next(csv.reader(handle), None)
    if not header or len(header) != len(set(header)):
        raise ValueError("CSV needs a nonempty header with unique column names.")
    columns = [c for c in header if c in ALLOWED]
    if not columns:
        raise ValueError("No supported analytical columns found.")
    frame = pd.read_csv(path, usecols=columns, nrows=MAX_ROWS + 1,
                        encoding="utf-8-sig", dtype="string")
    if len(frame) > MAX_ROWS:
        raise ValueError("CSV exceeds the demo row limit.")
    if frame.empty:
        raise ValueError("CSV has no data rows.")
    for column in columns:
        if column in NUMERIC:
            frame[column] = pd.to_numeric(frame[column], errors="coerce")
            frame[column] = frame[column].replace([float("inf"), -float("inf")], float("nan"))
        else:
            frame[column] = frame[column].str.strip().replace("", pd.NA)
    return frame


def describe_schema(frame: pd.DataFrame) -> dict:
    """Send column names/types only; never send raw rows or category examples."""
    return {c: "number" if c in NUMERIC else "category" for c in frame.columns}
