"""Sum object sizes under S3 prefixes of the NVIDIA content bucket (no download)."""
import sys, urllib.parse, urllib.request, re
B = "https://omniverse-content-production.s3-us-west-2.amazonaws.com"
for pre in sys.argv[1:]:
    tok, tot, n = None, 0, 0
    while True:
        q = f"{B}/?list-type=2&prefix={urllib.parse.quote(pre)}&max-keys=1000" + (f"&continuation-token={urllib.parse.quote(tok)}" if tok else "")
        r = urllib.request.urlopen(q).read().decode()
        for k, s in re.findall(r"<Key>([^<]+)</Key>.*?<Size>(\d+)</Size>", r):
            if "/.thumbs/" in k: continue
            tot += int(s); n += 1
        m = re.search(r"<NextContinuationToken>([^<]+)", r)
        if not m: break
        tok = m.group(1)
    print(f"{tot/1e6:8.1f} MB {n:5d} files  {pre}")
