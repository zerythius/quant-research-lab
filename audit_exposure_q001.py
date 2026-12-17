"""Count archived 2020–2024 result cells, not human views or independent trials."""
import argparse
import csv
from io import StringIO
from pathlib import Path
from zipfile import ZipFile

from verify_q001_lock import BUNDLES, DIR, ROOT, bundle_hashes, policy, require, sha

SPECS = {
    "3B": (BUNDLES[2], ("summary","costs")),
    "4": (BUNDLES[3], ("tests","subperiods","outliers","leave_year_out")),
    "4B": (BUNDLES[4], ("timing","costs")),
    "4C": (BUNDLES[5], ("regime","calendar","by_year_regime","periods","months","quarters","rolling")),
}


def ledger(folder):
    policy()
    output = StringIO()
    writer = csv.writer(output,lineterminator="\n")
    writer.writerow(["phase","table","rows","raw_p_cells","holm_cells","delta_cells",
                     "weekday_adjusted_cells","source_sha256"])
    for phase,(name, tables) in SPECS.items():
        receipts = bundle_hashes(folder,name)
        with ZipFile(folder/name) as z:
            for table in tables:
                member = table+".csv"
                raw = z.read(member)
                require(sha(raw)==receipts["members"][member], "Archive changed")
                rows = list(csv.DictReader(StringIO(raw.decode())))
                p = sum(bool(v) for r in rows for k,v in r.items() if k.endswith("_p"))
                adjusted = sum(bool(v) for r in rows for k,v in r.items() if k.endswith("_holm"))
                writer.writerow([phase,member,len(rows),p,adjusted,
                                 sum(bool(r.get("delta")) for r in rows),
                                 sum(bool(r.get("weekday_weighted_delta")) for r in rows),sha(raw)])
    return output.getvalue()


if __name__ == "__main__":
    cli = argparse.ArgumentParser(allow_abbrev=False,description=__doc__)
    cli.add_argument("bundles",type=Path)
    result = ledger(cli.parse_args().bundles)
    require(result == (ROOT/DIR/"EXPOSURE.csv").read_text(), "Exposure counts changed")
    print(result,end="")
