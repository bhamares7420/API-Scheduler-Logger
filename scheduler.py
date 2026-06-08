import argparse 
import datetime as dt
import threading
import logging
from urllib import request, error
import config
import utils

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
handler = logging.FileHandler(config.LOG_FILE)
handler.setFormatter(logging.Formatter("%(message)s"))
logger.addHandler(handler)
logger.propagate = False


def call_ifconfig(target_time: dt.datetime, call_id: int = 1) -> None:
    try:
        req = request.Request(config.API_URL, headers={"User-Agent": "Mozilla/5.0", "Accept": "text/plain"})
        with request.urlopen(req, timeout=10) as res:
            res.read()
        msg = f"{target_time:%Y-%m-%d %H:%M:%S}: Successfully called API at ifconfig.co"
        logger.info(msg)
    except Exception as e:
        msg = f"{target_time:%Y-%m-%d %H:%M:%S}: Failed to call API at ifconfig.co"
        logger.error(msg)
    print(f"{msg} (Call #{call_id})")


def run_group(group_dt: dt.datetime, timestamps: list[str], wait: bool = False) -> None:
    if wait:
        print(f"Scheduled {len(timestamps)} call(s) pending for {group_dt:%H:%M:%S}...")  # <-- add this
        utils.wait_until(group_dt)
    threads = [threading.Thread(target=call_ifconfig, args=(group_dt, i)) for i, _ in enumerate(timestamps, 1)]
    for t in threads: t.start()
    for t in threads: t.join()

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--timestamps", "-t", required=True)
    args = parser.parse_args()

    timestamps = utils.clean_timestamps(args.timestamps)
    if not timestamps:
        print("No valid timestamps.")
        return

    grouped = utils.group_by_exact_second(timestamps)
    past_or_now, future = utils.split_past_and_future(grouped)

    for group_dt, ts_list in past_or_now.items():
        run_group(group_dt, ts_list)

    threads = [threading.Thread(target=run_group, args=(gdt, tsl, True)) for gdt, tsl in future.items()]
    for t in threads: t.start()
    for t in threads: t.join()

    print("All calls finished. Check log file:", config.LOG_FILE)


if __name__ == "__main__":
    main()