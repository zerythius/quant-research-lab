"""Q001 exploratory Phase 4C. Descriptive attribution on the locked v1.0.0 sample."""
import argparse
import csv
import json
import math
import platform
import tempfile
from bisect import bisect_left
from collections import Counter, defaultdict, deque
from datetime import date, datetime, time, timedelta
from decimal import Decimal as D
from pathlib import Path
from statistics import stdev

import duckdb

from audit_history import JST, dates
from src.quant_lab.backtesting.metrics import write
from src.quant_lab.backtesting.snapshot import DATA, STUDY, PINS, digest, verify
from src.quant_lab.strategies.gotobi import FIRST, STOP
from stress_q001 import FOCUS, check_phase3b

HORIZON, HISTORY, MIN_PRIOR = 20, 252, 60
SCHEDULE = STUDY/"calendar/schedule.csv"
SCHEDULE_SHA = "e8dbb672ed30907dad34f4d108699138964bd04f9b2825fcc68d8928458663aa"
REGIMES = ("low", "medium", "high", "warmup")
MODELS = {"bid_ask":"quoted_pips", "fixed_2":"baseline_pips"}
LABEL = "exploratory"


def closes(db, path):
    db.execute("SET TimeZone='Asia/Tokyo'")
    rows = db.execute("""SELECT timestamp_utc::DATE, (bid_close+ask_close)/2
        FROM read_parquet(?) WHERE (timestamp_utc AT TIME ZONE 'Asia/Tokyo')::TIME = TIME '16:59:00'
        ORDER BY timestamp_utc""", [str(path)]).fetchall()
    if len(rows) != len(dict(rows)) or any(not FIRST <= d < STOP or v <= 0 for d,v in rows):
        raise ValueError("Invalid daily close")
    return dict(rows)


def quantile(values, q):
    seq = sorted(values)
    pos = (len(seq)-1)*q
    i = int(pos)
    return seq[i] + (pos-i)*(seq[math.ceil(pos)] - seq[i])


def labels(prices):
    """Never bridge absent weekday closes. Calibrate only after 60 earlier estimates."""
    returns = deque(maxlen=HORIZON)
    history = deque(maxlen=HISTORY)
    previous = None
    result = {}
    for d in dates(min(prices), max(prices)):
        if d.weekday() >= 5:
            continue
        close = prices.get(d)
        if previous is not None and close is not None:
            returns.append((d, math.log(close/previous)))
            if len(returns) == HORIZON:
                vol = stdev(x for _,x in returns) * math.sqrt(252)*100
                low = high = None
                label = "warmup"
                if len(history) >= MIN_PRIOR:
                    low, high = quantile(history,1/3), quantile(history,2/3)
                    label = "low" if vol <= low else "medium" if vol <= high else "high"
                t = datetime.combine(d, time(17), JST)
                result[t] = dict(analysis=LABEL, asof_jst=t.isoformat(), first_return=returns[0][0],
                                 sigma_pct=vol, prior_n=len(history), lower_pct=low,
                                 upper_pct=high, regime=label)
                history.append(vol)
        previous = close
    return result


def prior_at(index, entry):
    if entry.utcoffset() is None or not FIRST <= entry.astimezone(JST).date() < STOP:
        raise ValueError("Invalid in-sample entry")
    i = bisect_left(index, entry)
    return index[i-1] if i else None


def event_map():
    if digest(SCHEDULE) != SCHEDULE_SHA:
        raise ValueError("Calendar changed")
    events = {}
    with SCHEDULE.open() as f:
        for r in csv.DictReader(f):
            if r["included"] != "1":
                continue
            d = date.fromisoformat(r["target"])
            n = date.fromisoformat(r["nominal"])
            if d in events or (d != n and (d.weekday()!=4 or n <= d)):
                raise ValueError("Unexpected shift")
            events[d] = n
    if len(events)!=342 or sum(d != n for d,n in events.items()) != 100:
        raise ValueError("Unexpected calendar")
    return events


def observations(baseline, factors):
    events = event_map()
    index = sorted(factors)
    obs = defaultdict(list)
    for (s,group,key),r in check_phase3b(baseline).items():
        if "quoted_pips" not in r:
            continue
        d = date.fromisoformat(key)
        if not FIRST <= d < STOP or (group=="gotobi") != (d in events):
            raise ValueError("Outside scope or calendar mismatch")
        t = prior_at(index,datetime.fromisoformat(r["entry_jst"]))
        n = events.get(d)
        obs[s].append(dict(analysis=LABEL, strategy=s, day=d, group=group, entry_jst=r["entry_jst"],
                           exit_jst=r["exit_jst"], nominal=n, weekday=d.isoweekday(),
                           kind=("regular" if n==d else "shifted") if n else "control",
                           asof_jst=t.isoformat() if t else None,
                           regime=factors[t]["regime"] if t else "warmup",
                           **{k:D(r[k]) for k in MODELS.values()}))
    for s in FOCUS:
        obs[s].sort(key=lambda r:r["day"])
        days = {r["day"] for r in obs[s]}
        if len(days) != len(obs[s]) or len(days) != (1232 if s=="B15" else 998):
            raise ValueError("Missing or duplicate dates")
    return obs


def avg(xs):
    return sum(xs, D(0))/len(xs) if xs else None


def num(v):
    return round(v,6) if v is not None else None


def measure(event, control, field):
    g, c = ([r[field] for r in part] for part in (event,control))
    mg, mc = avg(g), avg(c)
    weights = Counter(r["weekday"] for r in event)
    ctr = defaultdict(list)
    for r in control:
        ctr[r["weekday"]].append(r[field])
    matched = None
    if g and all(ctr[w] for w in weights):
        matched = mg - sum(avg(ctr[w])*n for w,n in weights.items())/len(g)
    return dict(g_n=len(g), c_n=len(c), g_mean=num(mg), c_mean=num(mc),
                delta=num(mg-mc) if g and c else None, weekday_weighted_delta=num(matched),
                g_win_pct=num(avg([D(100)*(x>0) for x in g])),
                c_win_pct=num(avg([D(100)*(x>0) for x in c])),
                g_total=sum(g) if g else None, g_worst=min(g,default=None),
                g_best=max(g,default=None), g_without_worst=num(avg(sorted(g)[1:])))


def rolling_windows():
    months = [f"{y}-{m:02}" for y in range(2020,2025) for m in range(1,13)]
    for i in range(11,60):
        yield months[i-11],months[i]


def summarize(obs):
    tables = defaultdict(list)
    for s in FOCUS:
        records = obs[s]

        def emit(table, period, axis, bucket, rows, select=None, reference="same_slice"):
            events = [r for r in rows if r["group"]=="gotobi" and (not select or select(r))]
            controls = [r for r in rows if r["group"]=="control"]
            for model,field in MODELS.items():
                tables[table].append(dict(analysis=LABEL, strategy=s, model=model, period=period,
                        axis=axis, bucket=bucket, control_scope=reference,
                        **measure(events,controls,field)))

        def subset(rows, test):
            return [r for r in rows if test(r)]

        for period in ("2020-2024", "2023", "other_years"):
            rows = [r for r in records if period=="2020-2024" or
                    ((r["day"].year==2023) == (period=="2023"))]
            emit("periods",period,"period","all",rows)
            for reg in REGIMES:
                emit("regime",period,"regime",reg,subset(rows,lambda r:r["regime"]==reg))
            for w in range(1,6):
                emit("calendar",period,"weekday",w,subset(rows,lambda r:r["weekday"]==w))
            friday = subset(rows,lambda r:r["weekday"]==5)
            for name,days in (("friday",friday),("other",subset(rows,lambda r:r["weekday"]!=5))):
                emit("calendar",period,"friday",name,days)
            for k in ("regular","shifted"):
                emit("calendar",period,"kind",k,rows,lambda r:r["kind"]==k,"all_period")
                emit("calendar",period,"friday_kind",k,friday,lambda r:r["kind"]==k,"friday")
            for n in (5,10,15,20,25,30):
                emit("calendar",period,"nominal",n,rows,lambda r:r["nominal"].day==n,"all_period")
        for y in range(2020,2025):
            year = subset(records,lambda r:r["day"].year==y)
            emit("periods",str(y),"year",y,year)
            for reg in REGIMES:
                days = subset(year,lambda r:r["regime"]==reg)
                emit("by_year_regime",str(y),"regime",reg,days)
                for k in ("regular","shifted"):
                    emit("by_year_regime",str(y),reg,k,days,lambda r:r["kind"]==k,"same_regime_year")
            for q in range(4):
                emit("quarters",f"{y}-Q{q+1}","quarter",q+1,
                     subset(year,lambda r:(r["day"].month-1)//3==q))
            for m in range(1,13):
                emit("months",f"{y}-{m:02}","month",m,subset(year,lambda r:r["day"].month==m))
        for start,end in rolling_windows():
            window = subset(records,lambda r:start <= str(r["day"])[:7] <= end)
            emit("rolling",end,"start_month",start,window)
    return tables


def run(snapshot, baseline, output):
    if output.exists():
        raise FileExistsError("Use fresh output")
    verify(snapshot)
    with duckdb.connect() as db:
        prices = closes(db,snapshot/DATA)
    factors = labels(prices)
    obs = observations(baseline, factors)
    tables = summarize(obs)
    tables["volatility"] = list(factors.values())
    tables["observations"] = [r for s in FOCUS for r in obs[s]]
    manifest = dict(analysis=LABEL, scope="2020-2024 JST", dataset="v1.0.0", pins=PINS,
                    schedule_sha256=SCHEDULE_SHA, trades_sha256=digest(baseline/"trades.csv"),
                    engine_sha256=digest(Path(__file__)), phase3b_guard_sha256=digest(Path(__file__).with_name("stress_q001.py")),
                    holdout_accessed=False, strategies=FOCUS, close_jst="17:00", log_returns=HORIZON,
                    threshold_history=HISTORY, prior_min=MIN_PRIOR, daily_closes=len(prices),
                    rolling_calendar_months=12, python=platform.python_version(), duckdb=duckdb.__version__)
    output.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        out = Path(tmp)/"results"
        out.mkdir()
        for name, rows in tables.items():
            write(out/(name+".csv"),rows)
        (out/"manifest.json").write_text(json.dumps(manifest,indent=2,sort_keys=True)+"\n")
        (out/"SHA256SUMS").write_text("".join(f"{digest(p)}  {p.name}\n" for p in sorted(out.iterdir())))
        out.rename(output)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for arg in ("snapshot","baseline","output"):
        cli.add_argument(arg, type=Path)
    opts = cli.parse_args()
    run(opts.snapshot,opts.baseline,opts.output)
