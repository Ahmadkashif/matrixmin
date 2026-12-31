"""Download the public wpt.fyi summary files used in the study, one at a time. Usage: fetch.py <folder>"""

import gzip
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

SNAPSHOTS = {"june": "2026-06-07", "june-again": "2026-06-04", "september": "2026-09-20", "december": "2026-12-18"}
MAIN = [("chrome", "chrome", "stable"), ("edge", "edge", "stable"), ("firefox", "firefox", "stable"), ("safari", "safari", "stable"), ("chrome-android", "chrome_android", "stable")]
# (snapshot, name here, product, label, day to be nearest to, only versions starting with)
WANT = [(s, n, p, lab, day, "") for s, day in SNAPSHOTS.items() for n, p, lab in MAIN if s != "june-again" or n in ("chrome", "firefox", "safari")]
WANT += [("june", "safari-previous", "safari", "stable", "2025-09-10", "18"), ("september", "safari-previous", "safari", "stable", "2026-09-16", "26"), ("december", "safari-previous", "safari", "stable", "2026-09-16", "26")]
WANT += [("december", "webkitgtk", "webkitgtk", "stable", "2026-12-21", ""), ("december", "firefox-android", "firefox_android", "nightly", "2026-12-18", "")]
WANT += [(s, n, p, lab, SNAPSHOTS[s], "") for s in ("june", "december") for n, p, lab in (("safari-preview", "safari", "preview"), ("firefox-beta", "firefox", "beta"))]

# Chrome on the very same test files as each older Safari run, used to drop tests that were edited since
SAME_FILES = [("june", "chrome-then", "7b8cf4a0bc"), ("december", "chrome-then", "39371374c6")]


def get(url):
    time.sleep(1.5)
    q = urllib.request.Request(url, headers={"User-Agent": "data-check/1.0", "Accept-Encoding": "gzip"})
    with urllib.request.urlopen(q, timeout=120) as r:  # any refusal, such as 403 or 429, stops the script
        raw = r.read()
    return gzip.decompress(raw) if raw[:2] == b"\x1f\x8b" else raw


def days(text):
    return time.mktime(time.strptime(text[:10], "%Y-%m-%d")) / 86400


def save(out, seen, key, r):
    body = get(r["results_url"])
    (out / f"{r['id']}.json.gz").write_bytes(gzip.compress(body, 6))
    seen[key] = {k: r[k] for k in ("id", "browser_name", "browser_version", "os_name", "os_version", "revision", "time_start", "time_end", "results_url")}
    (out / "runs.json").write_text(json.dumps(seen, indent=1))
    print(key, r["browser_version"], r["time_start"][:10], r["revision"], len(json.loads(body)), "tests", flush=True)


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    log = out / "runs.json"
    seen = json.loads(log.read_text()) if log.exists() else {}
    for snap, name, product, label, day, version in WANT + [(s, n, "chrome", "stable", "", sha) for s, n, sha in SAME_FILES]:
        key = f"{snap}/{name}"
        if key in seen:
            continue
        if not day:
            q = {"product": product, "label": ["master", label], "sha": version, "max-count": 1}
            save(out, seen, key, json.loads(get("https://wpt.fyi/api/runs?" + urllib.parse.urlencode(q, doseq=True)))[0])
            continue
        span = [time.strftime("%Y-%m-%dT00:00:00Z", time.localtime((days(day) + d) * 86400)) for d in (-12, 5)]
        q = {"product": product, "label": ["master", label], "from": span[0], "to": span[1], "max-count": 60}
        runs = json.loads(get("https://wpt.fyi/api/runs?" + urllib.parse.urlencode(q, doseq=True)))
        runs = [r for r in runs if r["browser_version"].startswith(version)]
        if not runs:
            print(key, "no run found")
            continue
        r = min(runs, key=lambda r: abs(days(r["time_start"]) - days(day)))
        save(out, seen, key, r)
