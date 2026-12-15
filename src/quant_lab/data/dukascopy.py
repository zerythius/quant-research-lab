"""USDJPY daily UTC minute archives. All prices in integer thousandths of JPY."""
import hashlib
import json
import lzma
import math
import struct
import time
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

RECORD = struct.Struct(">5If")


def location(day, side, fmt):
    if fmt == "bi5":
        key = f"USDJPY/{day.year}/{day.month-1:02}/{day.day:02}/{side}_candles_min_1.bi5"
        return key, "https://datafeed.dukascopy.com/datafeed/" + key
    key = f"USD-JPY/{side}/{day.year}/{day.month}/{day.day}.json"
    url = "https://jetta.dukascopy.com/v1/candles/minute/" + key[:-5]
    return key, url


def records(payload, day, fmt):
    if fmt == "bi5":
        raw = lzma.decompress(payload, memlimit=128 << 20)
        if not raw or len(raw) % RECORD.size:
            raise ValueError("invalid BI5 length")
        for sec, o, c, low, h, volume in RECORD.iter_unpack(raw):
            yield sec, o, h, low, c, volume
        return

    obj = json.loads(payload, parse_float=Decimal)
    fields = ("open", "high", "low", "close")
    cols = [obj[k] for k in ("times", "opens", "highs", "lows", "closes", "volumes")]
    if not cols[0] or any(len(col) != len(cols[0]) for col in cols):
        raise ValueError("empty or misaligned minute columns")
    start = int(datetime.combine(day, datetime.min.time(), UTC).timestamp()) * 1000
    offset = obj["timestamp"] - start
    scale = Decimal(obj["multiplier"]) * 1000
    prices = [Decimal(obj[k]) * 1000 for k in fields]
    if obj["shift"] != 60000 or scale <= 0:
        raise ValueError("unexpected interval or multiplier")
    for delta, *changes, volume in zip(*cols):
        if type(delta) is not int or delta < 0 or any(type(v) is not int for v in changes):
            raise ValueError("invalid delta")
        offset += delta * 60000
        prices = [p + d * scale for p, d in zip(prices, changes)]
        if offset % 60000 or any(p != int(p) for p in prices):
            raise ValueError("unexpected timestamp or price resolution")
        yield offset // 1000, *map(int, prices), volume


def decode(payload, day, fmt):
    bars, rejected, seen = {}, {}, {}
    for row in records(payload, day, fmt):
        sec, o, h, low, c, vol = row
        if sec % 60 or not 0 <= sec < 86400:
            raise ValueError("invalid minute offset")
        if sec in seen and seen[sec] != row:
            rejected[sec] = "conflict"
            bars.pop(sec, None)
        elif sec not in seen:
            seen[sec] = row
            if not math.isfinite(vol) or vol <= 0:
                rejected[sec] = "no_volume"
            elif not 0 < low <= min(o, c) <= max(o, c) <= h:
                rejected[sec] = "invalid_ohlc"
            else:
                bars[sec] = (o, h, low, c)
    return bars, rejected


def sha(data):
    return hashlib.sha256(data).hexdigest()


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".part")
    tmp.write_bytes(data)
    tmp.replace(path)


def write_json(path, obj):
    save(path, json.dumps(obj, indent=2, sort_keys=True).encode())


class AccessError(RuntimeError):
    pass


def download(url, delay):
    for attempt in range(4):
        time.sleep(delay if not attempt else max(delay, 2**attempt))
        try:
            with urlopen(url, timeout=45) as response:
                if response.status != 200:
                    raise AccessError(f"HTTP {response.status} {url}")
                data = response.read()
                if data:
                    return data
                raise ValueError("empty response")
        except HTTPError as exc:
            if exc.code in (401, 403, 429):
                raise AccessError(f"HTTP {exc.code}, stop. Retry-After: {exc.headers.get('Retry-After')}") from exc
            if exc.code < 500 or attempt == 3:
                raise
        except (URLError, TimeoutError):
            if attempt == 3:
                raise


def acquire(root, day, side, args):
    key, url = location(day, side, args.format)
    path = root / "raw" / args.format / key
    meta = Path(str(path) + ".meta")
    if path.is_file():
        body = path.read_bytes()
        if meta.exists():
            info = json.loads(meta.read_text())
            if info["sha256"] != sha(body):
                raise ValueError(f"SHA mismatch: {path}")
        else:
            info = {"origin": "local", "downloaded_utc": None}
    else:
        if args.offline:
            raise FileNotFoundError(path)
        body = download(url, args.delay)
        info = {"origin": "http", "downloaded_utc": datetime.now(UTC).isoformat()}
    bars, rejected = decode(body, day, args.format)
    info.update(url=url, sha256=sha(body), rows=len(bars), raw=str(path.relative_to(root)))
    if not path.exists():
        save(path, body)
    if not meta.exists():
        write_json(meta, info)
    return bars, rejected, info
