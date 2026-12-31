"""Pack the downloaded summaries into the small table in the repo. Usage: pack.py <folder with runs.json>"""

import json
import lzma
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from matrixmin import read  # noqa: E402

SIX = ["chrome", "edge", "firefox", "safari", "chrome-android", "safari-previous"]
COLUMNS = {"june": SIX, "september": SIX + ["chrome-again"], "december": SIX + ["safari-preview", "firefox-beta", "webkitgtk", "firefox-android"]}
THEN = {"june": "june/chrome-then", "september": "december/chrome-then", "december": "december/chrome-then"}

if __name__ == "__main__":
    src = Path(sys.argv[1])
    runs = json.loads((src / "runs.json").read_text())
    raw = lambda key: json.loads(__import__("gzip").decompress((src / f"{runs[key]['id']}.json.gz").read_bytes()))  # noqa: E731
    packed, scripted, edited = {}, set(), {}
    for snap, names in COLUMNS.items():
        files = {n: raw("december/chrome-then" if n == "chrome-again" else f"{snap}/{n}") for n in names}
        then, now = raw(THEN[snap]), files["chrome"]
        # the older Safari ran older test files: drop its verdict where Chrome's count of checks differs
        gone = [t for t in files["safari-previous"] if t in now and (t not in then or then[t]["c"][1] != now[t]["c"][1])]
        edited[snap] = len(gone)
        for t in gone:
            del files["safari-previous"][t]
        for f in files.values():
            scripted |= {t for t, v in f.items() if v["c"][1]}
        packed[snap] = read.rows({n: {t: read.wpt_verdict(v) for t, v in f.items()} for n, f in files.items()})
    lines = []
    for t in sorted(set().union(*packed.values())):
        lines.append("\t".join(["s" if t in scripted else "o", t] + [packed[s].get(t, "-" * len(c)) for s, c in COLUMNS.items()]))
    out = Path(__file__).parents[1] / "src/matrixmin/data"
    out.mkdir(exist_ok=True)
    (out / "results.tsv.xz").write_bytes(lzma.compress(("\n".join(lines) + "\n").encode(), preset=9 | lzma.PRESET_EXTREME))
    meta = {"columns": COLUMNS, "edited": edited, "runs": {k: {x: v[x] for x in ("id", "browser_version", "os_name", "os_version", "revision", "time_start", "results_url")} for k, v in runs.items()}}
    (out / "runs.json").write_text(json.dumps(meta, indent=1) + "\n")
    print(len(lines), "tests", edited, (out / "results.tsv.xz").stat().st_size, "bytes")
