"""Phase 3A. Fixed UTC allowlist, no year-range expansion, no holdout inputs."""
from argparse import Namespace
from contextlib import closing
from datetime import date
from pathlib import Path

import duckdb

from src.quant_lab.data.dukascopy import DailyConnection, write_json
from src.quant_lab.data.pipeline import process

TARGETS = tuple(map(date.fromisoformat, ("2021-04-30", "2023-09-04", "2023-11-08", "2023-11-09")))


def recover(root):
    base = root / "processed/bi5"
    done = {}
    with closing(duckdb.connect()) as db, closing(DailyConnection()) as client:
        db.execute("SET TimeZone='UTC'")
        args = Namespace(root=root, client=client, offline=False, format="bi5",
                         delay=5.0, rebuild=True)
        for day in TARGETS:
            meta = process(db, args, day, base)
            if meta["status"] != "paired" or set(meta["inputs"]) != {"BID", "ASK"}:
                raise ValueError(f"Incomplete partition {day}")
            done[str(day)] = meta["rows"]
            print(day, meta["rows"], flush=True)
    write_json(root / "recovered.json", done)


if __name__ == "__main__":
    recover(Path("batch"))
