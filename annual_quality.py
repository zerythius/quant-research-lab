"""Publish only JST minute availability for QC. No price or return fields."""
import argparse
import json
from contextlib import closing
from datetime import date, datetime, timedelta
from pathlib import Path

import duckdb

from src.quant_lab.data.dukascopy import location, records, sha, write_json
from src.quant_lab.data.pipeline import JST, DAY


def build(root, first, last, target):
    base = root / "processed/bi5"
    begin = datetime.combine(first, datetime.min.time(), JST)
    midnight = int(begin.timestamp()//60)
    masks = bytearray(b'?' * ((last-first).days+1) * 1440)
    ledger = {}
    with closing(duckdb.connect()) as db:
        db.execute("SET TimeZone='UTC'")
        day = first - DAY
        while day <= last:
            name = str(day)
            offset = (day-first).days*1440 + 540
            path = base / "manifest" / (name+".json")
            meta = json.loads(path.read_text()) if path.exists() else {}
            ledger[name] = {"status":meta.get("status","unavailable")}
            flags = bytearray(b'?'*1440)
            if day.weekday()==5:
                flags[:] = b'S'*1440
            else:
                present = [set(),set()]
                zeros = set()
                for idx,side in enumerate(("BID","ASK")):
                    p = root/"raw/bi5"/location(day,side,"bi5")[0]
                    if not p.exists():
                        continue
                    body = p.read_bytes()
                    digest = sha(body)
                    if digest != json.loads(Path(str(p)+".meta").read_text())["sha256"]:
                        raise ValueError(f"Bad raw hash {p}")
                    ledger[name][side]=digest
                    for row in records(body,day,"bi5"):
                        minute = row[0]//60
                        present[idx].add(minute)
                        if row[-1]==0:
                            zeros.add(minute)
                if all(present):
                    flags[:] = b'M'*1440
                    for m in present[0]&present[1]:
                        flags[m] = ord('Z' if m in zeros else 'R')
                if meta.get("status")=="paired":
                    parquet=base/f"bars/{day.year}/{day}.parquet"
                    if sha(parquet.read_bytes()) != meta["sha256"]:
                        raise ValueError(f"Bad parquet hash {name}")
                    ledger[name]["parquet"]=meta["sha256"]
                    rows=db.execute("SELECT epoch(timestamp_utc) FROM read_parquet(?)",
                                    [str(parquet)]).fetchall()
                    if len(rows)!=meta["rows"]:
                        raise ValueError(name)
                    for (epoch,) in rows:
                        m=int(epoch//60)-midnight-offset
                        if epoch%60 or not 0<=m<1440 or flags[m]!=ord('R'):
                            raise ValueError(f"Invalid, duplicate or zero-volume minute {name}")
                        flags[m]=ord('V')
            lo,hi=max(0,offset),min(len(masks),offset+1440)
            masks[lo:hi]=flags[lo-offset:hi-offset]
            day+=DAY
    target.mkdir(exist_ok=True,parents=True)
    write_json(target/"ledger.json", ledger)
    daily={str(first+i*DAY):masks[i*1440:(i+1)*1440].decode()
           for i in range(len(masks)//1440)}
    write_json(target/"availability.json",daily)
    print(first,last,"valid",masks.count(b'V'),"unknown",masks.count(b'?'))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("first", type=date.fromisoformat)
    parser.add_argument("last", type=date.fromisoformat)
    args=parser.parse_args()
    build(Path("batch"),args.first,args.last,Path("qc"))
