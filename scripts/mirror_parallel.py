#!/usr/bin/env python3
"""Mirror NVIDIA content-bucket prefixes into assets/nvidia (S3 layout, minus 'Assets/'), 16 downloads at a time."""
import re, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
B = "https://omniverse-content-production.s3-us-west-2.amazonaws.com"
DEST = Path(__file__).resolve().parents[1] / "assets" / "nvidia"
def keys(pre):
    tok = None
    while True:
        q = f"{B}/?list-type=2&prefix={urllib.parse.quote(pre)}&max-keys=1000" + (f"&continuation-token={urllib.parse.quote(tok)}" if tok else "")
        r = urllib.request.urlopen(q, timeout=60).read().decode()
        for k, s in re.findall(r"<Key>([^<]+)</Key>.*?<Size>(\d+)</Size>", r):
            if "/.thumbs/" not in k and not k.endswith("/"):
                yield k, int(s)
        m = re.search(r"<NextContinuationToken>([^<]+)", r)
        if not m: return
        tok = m.group(1)
def get(item):
    k, size = item
    out = DEST / k[len("Assets/"):]
    if out.exists() and out.stat().st_size == size: return 0
    out.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(4):
        try:
            tmp = out.with_suffix(out.suffix + ".part")
            with urllib.request.urlopen(f"{B}/{urllib.parse.quote(k)}", timeout=120) as r, open(tmp, "wb") as f:
                while chunk := r.read(1 << 20): f.write(chunk)
            tmp.rename(out); return size
        except Exception as e:  # noqa: BLE001
            err = e
    print("FAIL", k, err, flush=True); return 0
items = [kv for p in sys.argv[1:] for kv in keys(p)]
print(f"{len(items)} files, {sum(s for _, s in items)/1e6:.0f} MB", flush=True)
done = 0
with ThreadPoolExecutor(16) as ex:
    for n, s in enumerate(ex.map(get, items), 1):
        done += s
        if n % 50 == 0: print(f"{n}/{len(items)} files, {done/1e6:.0f} MB new", flush=True)
print("DONE", flush=True)
