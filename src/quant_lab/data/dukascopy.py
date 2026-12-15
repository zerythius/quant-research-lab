"""USDJPY daily UTC minute archives. All prices in integer thousandths of JPY."""
import hashlib
import json
import lzma
import math
import random
import sys
from email.utils import parsedate_to_datetime
from http.client import IncompleteRead, RemoteDisconnected
import struct
import time
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from http.client import HTTPSConnection
from urllib.parse import urlsplit
from contextlib import contextmanager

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


def retry_seconds(value):
    """Retry-After is either a count of seconds or an HTTP date."""
    if not value:
        return 0
    value = value.strip()
    if value.isascii() and value.isdigit():
        return int(value) if len(value) < 12 else 10**12
    try:
        deadline = parsedate_to_datetime(value)
        if deadline.tzinfo is None:
            deadline = deadline.replace(tzinfo=UTC)
        return max(0, math.ceil(deadline.timestamp() - time.time()))
    except (ValueError, TypeError, OverflowError, OSError):
        return 0


class DailyConnection:
    """Reuse TLS for a serial batch of daily archives on one host."""

    def __init__(self):
        self.connection = None

    def close(self):
        if self.connection is not None:
            self.connection.close()
            self.connection = None

    @contextmanager
    def open(self, request, timeout):
        parts = urlsplit(request.full_url)
        if parts.scheme != "https" or parts.hostname not in (
            "datafeed.dukascopy.com", "jetta.dukascopy.com"
        ):
            raise AccessError("Unexpected source")
        if self.connection is None or self.connection.host != parts.hostname:
            self.close()
            self.connection = HTTPSConnection(parts.hostname, timeout=timeout)
        try:
            self.connection.request("GET", parts.path, headers=dict(request.header_items()))
            with self.connection.getresponse() as response:
                if response.status >= 400:
                    raise HTTPError(request.full_url, response.status, response.reason,
                                    response.headers, None)
                yield response
        except Exception:
            self.close()
            raise


def download(url, delay, client=None):
    request = Request(url, headers={
        "User-Agent": "QuantResearchLab/1.1 (+https://github.com/zerythius/quant-research-lab)",
        "Accept": "application/octet-stream, */*;q=0.1" if url.endswith(".bi5") else "application/json",
        "Accept-Encoding": "identity",
    })
    time.sleep(delay)
    for attempt in range(4):
        minimum = 0
        base = 3
        try:
            with (client.open if client else urlopen)(request, timeout=45) as response:
                if response.status != 200:
                    raise AccessError(f"HTTP {response.status} {url}")
                data = response.read()
                if not data:
                    raise ValueError("empty response")
                return data
        except HTTPError as exc:
            exc.close()
            reason = f"HTTP {exc.code}"
            if exc.code in (401, 403):
                raise AccessError(f"{reason}: access denied, stopping") from exc
            if exc.code not in (408, 429) and not 500 <= exc.code < 600:
                raise
            minimum = retry_seconds((exc.headers or {}).get("Retry-After"))
            if exc.code == 429:
                base = 30
        except (OSError, IncompleteRead, RemoteDisconnected) as exc:
            reason = type(exc).__name__
        if attempt == 3 or minimum > 600:
            error = AccessError if minimum or reason == "HTTP 429" else OSError
            raise error(f"{reason}: stopped at attempt {attempt+1}, Retry-After={minimum}s, {url}")
        wait = max(delay, minimum, base * 2**attempt) + random.uniform(0, 3)
        print(f"{reason}: retry {attempt+2}/4 in {wait:.1f}s, {url}", file=sys.stderr, flush=True)
        time.sleep(wait)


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
        body = download(url, args.delay, getattr(args, "client", None))
        info = {"origin": "http", "downloaded_utc": datetime.now(UTC).isoformat()}
    bars, rejected = decode(body, day, args.format)
    info.update(url=url, sha256=sha(body), rows=len(bars), raw=str(path.relative_to(root)))
    if not path.exists():
        save(path, body)
    if not meta.exists():
        write_json(meta, info)
    return bars, rejected, info
