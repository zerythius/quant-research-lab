"""Select newest quality artifacts for each year. No prices or raw archives."""
import argparse
import json
import hashlib
import re
import shutil
from datetime import date, timedelta
from pathlib import Path

from audit_history import audit


PATCH = Path(__file__).parent / "reports/Q001/v1.0.0/research_qc.json"


def apply_research_qc(dest):
    """Update copies of known pre-recovery QC only. No data access outside 2021/2023."""
    if not PATCH.exists():
        return
    for key, patch in json.loads(PATCH.read_text()).items():
        if key not in ("research-2021", "research-2023"):
            raise ValueError("Not a recovery year")
        folder = dest/key
        if not folder.exists():
            continue
        mask, ledger = folder/"availability.json", folder/"ledger.json"
        if any(hashlib.sha256(f.read_bytes()).hexdigest() != patch["inputs"][f.name]
               for f in (mask,ledger)):
            continue
        days, entries = json.loads(mask.read_text()), json.loads(ledger.read_text())
        for utc, update in patch["recovered"].items():
            flags = update["flags"]
            if len(flags)!=1440 or set(flags)-set("VZ") or entries[utc]["status"]!="error":
                raise ValueError("Invalid repair")
            nxt = str(date.fromisoformat(utc)+timedelta(days=1))
            if days[utc][540:]+days[nxt][:540] != "?"*1440:
                raise ValueError("Cannot replace a known minute")
            days[utc] = days[utc][:540]+flags[:900]
            days[nxt] = flags[900:]+days[nxt][540:]
            entries[utc] = update["ledger"]
        for path, data in ((mask,days),(ledger,entries)):
            path.write_text(json.dumps(data,indent=2,sort_keys=True))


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
    apply_research_qc(dest)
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
