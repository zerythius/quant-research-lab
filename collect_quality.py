"""Select newest quality artifacts for each year. No prices or raw archives."""
import argparse
import json
import re
import shutil
from datetime import date
from pathlib import Path

from audit_history import audit


def assemble(incoming, output, limit):
    selected = {}
    for folder in incoming.iterdir():
        match = re.fullmatch(r"qc-(research|holdout)-(202[0-6])-(\d+)", folder.name)
        if not match:
            continue
        zone, year, attempt = match.groups()
        if (int(year)>=2025) != (zone=="holdout"):
            raise ValueError("Wrong partition")
        key = f"{zone}-{year}"
        if key not in selected or int(attempt)>selected[key][0]:
            selected[key]=(int(attempt),folder)
    dest=output/"quality"
    if dest.exists():
        raise ValueError("Choose a fresh output directory")
    for key,(_,folder) in selected.items():
        (dest/key).mkdir(parents=True)
        for name in ("availability.json","ledger.json"):
            shutil.copyfile(folder/name,dest/key/name)
    last=dest/"holdout-2026"/"availability.json"
    if last.exists():
        limit=min(limit,date.fromisoformat(max(json.loads(last.read_text()))))
    return audit(dest,output,limit)


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("incoming",type=Path)
    cli.add_argument("output",type=Path)
    cli.add_argument("--cutoff",type=date.fromisoformat,required=True)
    args=cli.parse_args()
    result=assemble(args.incoming,args.output,args.cutoff)
    if result["counts"]["unknown"]:
        raise SystemExit("Incomplete source coverage. See anomalies.csv")
