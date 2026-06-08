import datetime as dt
import time
from collections import defaultdict

def formatting_time(time_str: str) -> dt.time:
    
    # Parse HH:MM:SS string into a datetime.time object.
    
    time_str = time_str.strip().strip('"').strip("'")
    return dt.datetime.strptime(time_str, "%H:%M:%S").time()
def to_datetime_today(time_str: str) -> dt.datetime:
  
    today = dt.date.today()
    parsed_time = formatting_time(time_str)
    return dt.datetime.combine(today, parsed_time)


def clean_timestamps(raw: str) -> list[str]:

    # Clean comma-separated timestamp input from CLI.

    return [t.strip().strip('"').strip("'") for t in raw.split(",") if t.strip()]


def group_by_exact_second(timestamps: list[str]) -> dict[dt.datetime, list[str]]:

    # Group timestamps by exact datetime for today's date.

    groups = defaultdict(list)

    for ts in timestamps:
        try:
            target_dt = to_datetime_today(ts)
            groups[target_dt].append(ts)
        except ValueError:
            print(f"Skipping invalid timestamp: '{ts}'")

    return dict(sorted(groups.items()))


def split_past_and_future(
    groups: dict[dt.datetime, list[str]]
) -> tuple[dict[dt.datetime, list[str]], dict[dt.datetime, list[str]]]:
    now = dt.datetime.now()
    past_or_now = {}
    future = {}

    for target_dt, ts_list in groups.items():
        if target_dt <= now:
            past_or_now[target_dt] = ts_list
        else:
            future[target_dt] = ts_list

    return past_or_now, future


def wait_until(target: dt.datetime) -> None:
    
    # Wait until the target datetime is reached.
    
    while True:
        now = dt.datetime.now()
        remaining = (target - now).total_seconds()

        if remaining <= 0:
            break

        time.sleep(min(remaining, 0.1))