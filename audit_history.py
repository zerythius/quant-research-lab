"""Read only QC masks. No Parquet, prices, strategy results or holdout event evaluation."""
import argparse
import csv
import json
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

DAY = timedelta(days=1)
JST = timezone(timedelta(hours=9))
NY = ZoneInfo("America/New_York")
CAL = Path(__file__).parent/"research/Q001-gotobi/calendar"
COLUMNS = "scheduled valid zero_volume raw_missing rejected unknown outside_valid"
STATUS = dict(V="valid", Z="zero_volume", M="raw_missing", R="rejected",
              S="unknown", **{"?":"unknown"})


def dates(first, last):
    for i in range((last-first).days+1):
        yield first+i*DAY


def write(path, header, rows):
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open("w", encoding="utf8", newline="") as handle:
        writer=csv.writer(handle, lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(rows)


def calendar():
    holidays={date.fromisoformat(s) for s in (CAL/"japan-2020-2024.txt").read_text().splitlines()}
    used=set()
    for day in dates(date(2020,1,1), date(2024,12,31)):
        if day.day not in (5,10,15,20,25,30):
            continue
        wd=day.weekday()
        target=day
        reason="regular"
        if wd>=5 or (wd==0 and day in holidays):
            target-=DAY*((wd-4)%7)
            reason="weekend" if wd>=5 else "holiday_monday"
            if target in holidays:
                reason="friday_conflict"
        elif day in holidays:
            reason="holiday_excluded"
        if target in used:
            reason="duplicate"
        keep=reason not in ("friday_conflict","holiday_excluded","duplicate")
        if keep:
            used.add(target)
        yield day,target,reason,keep


def session(day):
    # FX week from Sunday 17:00 NY to Friday 17:00 NY.
    if day.weekday() not in (0,5,6):
        return 0,1440
    if day.weekday()==6:
        return 0,0
    boundary=datetime.combine(day-DAY,datetime.min.time(),NY).replace(hour=17).astimezone(JST)
    cut=60*boundary.hour
    return (cut,1440) if day.weekday()==0 else (0,cut)


def classify(day, mask):
    if len(mask)!=1440 or set(mask)-STATUS.keys():
        raise ValueError(f"Invalid mask for {day}")
    lo,hi=session(day)
    row=Counter(scheduled=hi-lo, outside_valid=mask.count("V")-mask[lo:hi].count("V"))
    for ch,n in Counter(mask[lo:hi]).items():
        row[STATUS[ch]]+=n
    return row


def row(key, counts):
    return [key]+[counts[k] for k in COLUMNS.split()]+[
        round(100*counts["valid"]/counts["scheduled"],5) if counts["scheduled"] else ""]


def events(out, research):
    def check(t):
        d=t.date()
        if d.year>=2025:
            raise ValueError("Holdout not allowed")
        i=t.hour*60+t.minute
        lo,hi=session(d)
        if not lo<=i<hi:
            return "closed"
        return STATUS[research[str(d)][i]] if str(d) in research else "unknown"

    schedule,windows=[],[]
    for nominal,d,reason,keep in calendar():
        if not keep:
            schedule.append([nominal,d,reason,0,"","","","",""])
            continue
        fixing=datetime.combine(d,datetime.min.time(),JST).replace(hour=9,minute=55)
        checks={}
        for side,hours in (("A",[22,23,*range(10)]),("B",range(11,23))):
            for h in hours:
                other=fixing.replace(hour=h,minute=0)-DAY*int(side=="A" and h>=22)
                start,end=(other,fixing) if side=="A" else (fixing,other)
                key=f"{side}{h:02}"
                a,b=check(start),check(end)
                checks[key]=int(a==b=="valid")
                windows.append([nominal,d,key,start.isoformat(),end.isoformat(),a,b,checks[key]])
        schedule.append([nominal,d,reason,1,check(fixing),checks["A23"],checks["A03"],
                         checks["B15"],sum(checks.values())])
    write(out/"gotobi.csv","nominal target reason included fix_0955 A23 A03 B15 valid_windows",schedule)
    write(out/"windows.csv","nominal effective strategy entry_jst exit_jst entry exit eligible",windows)
    return dict(included=sum(r[3] for r in schedule), nominal=len(schedule),
                fix_valid=sum(r[4]=="valid" for r in schedule),
                A23=sum(r[5] or 0 for r in schedule), A03=sum(r[6] or 0 for r in schedule),
                B15=sum(r[7] or 0 for r in schedule),
                windows=len(windows),valid_windows=sum(r[-1] for r in windows))


def audit(root,out,cutoff):
    if not date(2026,1,1)<=cutoff<=date(2026,12,31):
        raise ValueError("Explicit 2026 cutoff required")
    research={}
    months=defaultdict(Counter)
    years=defaultdict(Counter)
    total=Counter()
    daily=[]
    unknown="?"*1440
    for year in range(2020,2027):
        zone="research" if year<2025 else "holdout"
        path=root/f"{zone}-{year}"/"availability.json"
        masks=json.loads(path.read_text()) if path.exists() else {}
        if year<2025:
            research.update({k:v for k,v in masks.items() if date.fromisoformat(k).year<2025})
        for d in dates(date(year,1,1), min(cutoff,date(year,12,31))):
            c=classify(d,masks.get(str(d),unknown))
            daily.append(row(d,c))
            months[str(d)[:7]].update(c)
            years[year].update(c)
            total.update(c)
    suffix=" "+COLUMNS+" coverage_pct"
    write(out/"daily.csv","date"+suffix,daily)
    write(out/"anomalies.csv","date"+suffix,[r for r in daily if any(r[3:8])])
    write(out/"monthly.csv","month"+suffix,[row(k,v) for k,v in months.items()])
    write(out/"annual.csv","year"+suffix,[row(k,v) for k,v in years.items()]+[row("total",total)])
    result=dict(cutoff_jst=str(cutoff),counts=total,gotobi=events(out,research))
    (out/"summary.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))
    return result


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--calendar-only",action="store_true")
    p.add_argument("--root",type=Path,default=Path("quality"))
    p.add_argument("--out",type=Path,default=Path("history-report"))
    p.add_argument("--cutoff",type=date.fromisoformat)
    a=p.parse_args()
    if a.calendar_only:
        write(a.out/"schedule.csv","nominal target reason included",
              ([d,t,r,int(k)] for d,t,r,k in calendar()))
    elif not a.cutoff:
        p.error("--cutoff required")
    elif audit(a.root,a.out,a.cutoff)["counts"]["unknown"]:
        raise SystemExit("Missing source coverage, see anomalies.csv")
