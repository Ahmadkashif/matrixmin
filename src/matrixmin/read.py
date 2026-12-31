"""Read test results: wpt.fyi summary files, JUnit XML, or one CSV table."""

import csv
import gzip
import json
import xml.etree.ElementTree as ET
from pathlib import Path


def wpt_verdict(entry):
    """One wpt.fyi summary entry to "p", "-" or a tuple that describes the failure."""
    status, (good, total) = entry["s"], entry["c"]
    if status in ("S", "PF"):  # skipped, or a precondition was not met
        return "-"
    if status == "P" or (status == "O" and good == total):
        return "p"
    return (status, good, total)


def _junit(root):
    out = {}
    for case in root.iter("testcase"):
        name = " ".join(x for x in (case.get("classname"), case.get("name")) if x)
        kinds = {child.tag for child in case}
        now = "-" if "skipped" in kinds else ("fail",) if kinds & {"failure", "error"} else "p"
        if out.get(name) in (None, "-", "p") and not (now == "-" and name in out):  # one failure is enough
            out[name] = now
    return out


def results(path):
    """{test: verdict} for one browser's file."""
    raw = Path(path).read_bytes()
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    if raw.lstrip()[:1] == b"<":
        try:
            return _junit(ET.fromstring(raw))
        except ET.ParseError as e:
            raise ValueError(f"{path}: not readable as JUnit XML ({e})") from None
    try:
        return {t: wpt_verdict(v) for t, v in json.loads(raw).items()}
    except (ValueError, KeyError, TypeError, AttributeError):
        raise ValueError(f"{path}: neither a wpt.fyi summary file nor JUnit XML") from None


WORDS = {"pass": "p", "passed": "p", "ok": "p", "fail": ("fail",), "failed": ("fail",), "error": ("fail",), "skip": "-", "skipped": "-", "": "-"}


def table(path):
    """{browser: {test: verdict}} from a CSV with a test column and one column per browser."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = [r for r in csv.reader(f) if r]
    if not rows or len(rows[0]) < 3:
        raise ValueError(f"{path}: needs a header with a test column and at least two browsers")
    names, out = [x.strip() for x in rows[0][1:]], {}
    for line, r in enumerate(rows[1:], 2):
        for n, word in zip(names, r[1:] + [""] * len(names)):
            if word.strip().lower() not in WORDS:
                raise ValueError(f'{path}, line {line}: "{word}" is not pass, fail or skip')
            out.setdefault(n, {})[r[0]] = WORDS[word.strip().lower()]
    return out


def steady(runs):
    """Join repeated runs of one browser. A test that changed its mind gets no verdict."""
    first = dict(runs[0])
    shaky = set()
    for other in runs[1:]:
        for t, v in other.items():
            if t in first and "-" not in (first[t], v) and first[t] != v:
                shaky.add(t)
            elif first.get(t, "-") == "-":
                first[t] = v
    return {t: "-" if t in shaky else v for t, v in first.items()}, len(shaky)


def rows(per_browser):
    """{test: letters}, one letter per browser in the order given."""
    out, names = {}, list(per_browser)
    for t in sorted(set().union(*per_browser.values())):
        seen, row = {}, ""
        for n in names:
            v = per_browser[n].get(t, "-")
            row += v if isinstance(v, str) else seen.setdefault(v, chr(97 + len(seen)) if len(seen) < 15 else "o")
        out[t] = row
    return out
