"""The matrixmin command."""

import argparse
import os
import sys
import time
from pathlib import Path

from . import core, read


def load(files):
    """Turn name=file arguments, or one CSV table, into {browser: verdicts}."""
    if len(files) == 1 and "=" not in files[0]:
        return read.table(files[0]), []
    runs = {}
    for f in files:
        name, eq, path = f.partition("=")
        if not eq or not name or not path:
            raise ValueError(f"{f}: write each file as browser=file, or give one CSV table")
        runs.setdefault(name, []).append(read.results(path))
    if len(runs) < 2:
        raise ValueError("give results for at least two browsers")
    out, notes = {}, []
    for name, many in runs.items():
        out[name], shaky = read.steady(many)
        if len(many) > 1:
            notes.append(f"{name}: {len(many)} runs, {shaky:,} tests changed their mind and were dropped")
    if not notes:
        notes.append("One run each. A single broken run can change the answer; give a browser twice to drop unsteady tests.")
    return out, notes


def searcher(a):
    per, notes = load(a.files)
    counts, compared, everywhere = core.problems(read.rows(per).values(), apart=a.apart)
    s = core.Search(list(per), counts)
    if not compared:
        raise ValueError("no test has a pass or a fail in every browser, so there is nothing to compare")
    print(f"{compared:,} tests have a result in all {len(per)} browsers. {s.total:,} problems show in some browsers but not in others.")
    print(f"{everywhere:,} tests fail everywhere, so any browser finds them.")
    for n in notes:
        print(n)
    if not s.total:
        raise ValueError("the browsers never disagree, so any one of them will do")
    return s


def names(text):
    return [x.strip() for x in text.split(",") if x.strip()]


def prices(items):
    out = {}
    for x in items:
        name, _, value = x.partition("=")
        try:
            out[name] = float(value)
        except ValueError:
            out[name] = -1
        if not 0 <= out[name] < float("inf"):
            raise ValueError(f"--price {x}: write it as browser=number, such as safari=3")
    return out


def report(s, chosen, cost):
    so_far = 0
    for n, adds in s.order(chosen):
        so_far += adds
        print(f"  {n:<18} adds {adds:>7,}   {so_far / s.total:6.1%} caught so far" + (f"   price {cost.get(n, 1):g}" if cost else ""))
    left = [n for n in s.names if n not in chosen]
    if left:
        print("Left out:")
    for n in left:
        print(f"  {n:<18} would add {s.caught([*chosen, n]) - s.caught(chosen):,}")


def cmd_pick(a):
    if not 0 < a.target <= 100:
        raise ValueError("--target is a percentage above 0 and up to 100")
    cost = prices(a.price)
    s = searcher(a)
    chosen = s.smallest(a.target / 100, cost, names(a.keep))
    print(f"\n{'Cheapest' if cost else 'Smallest'} set that catches at least {a.target:g}%: {len(chosen)} of {len(s.names)} browsers")
    report(s, chosen, cost)
    return 0


def cmd_score(a):
    s = searcher(a)
    chosen = names(a.set)
    if not chosen:
        raise ValueError("--set needs at least one browser")
    chosen = list(dict.fromkeys(chosen))
    print(f"\n{', '.join(chosen)}: {s.share(chosen):.1%} of problems caught")
    report(s, chosen, {})
    print(f"Best set of the same size: {', '.join(s.best(len(chosen)))}, {s.share(s.best(len(chosen))):.1%}")
    return 0


def cmd_demo(a):
    from . import page, study

    start = time.time()
    r = study.study()
    d, j = r["scores"]["december"], r["scores"]["june"]
    print("Real results from the Web Platform Tests, bundled with this repo. No browser is run.")
    print(f"June 2026: {j['compared']:,} tests compared in six browsers, {j['problems']:,} problems.")
    print(f"Smallest set for 95%: {', '.join(r['pick'])}  ({j['pick']:.1%})")
    print(f"\nThe same set on December 2026 results ({d['problems']:,} problems):")
    print(f"  chosen set                       {d['pick']:.1%}")
    print(f"  three browsers with most failures {d['rival']:.1%}")
    print(f"  middle of all sets of three      {d['middle']:.1%}")
    print(f"  only problems new since June     {r['scores']['december-new']['pick']:.1%}")
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page.render(r), encoding="utf-8")
    print(f"\nWrote {out} in {time.time() - start:.1f} seconds")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="matrixmin", description="Find the smallest set of browsers that still catches the problems.")
    sub = ap.add_subparsers(dest="command", required=True)
    for name, run, text in (("pick", cmd_pick, "find the smallest set"), ("score", cmd_score, "score a set you name, for example on a later run")):
        p = sub.add_parser(name, help=text, description=text)
        p.add_argument("files", nargs="+", help="browser=file for each browser (wpt.fyi summary or JUnit XML), or one CSV table")
        p.add_argument("--apart", action="store_true", help="count different failures of one test as different problems")
        p.set_defaults(run=run)
        if name == "pick":
            p.add_argument("--target", type=float, default=95, help="percentage of problems to catch (default 95)")
            p.add_argument("--price", action="append", default=[], metavar="BROWSER=N", help="what a browser costs you; others cost 1")
            p.add_argument("--keep", default="", metavar="A,B", help="browsers that must be in the set")
        else:
            p.add_argument("--set", required=True, metavar="A,B", help="the browsers to score")
    p = sub.add_parser("demo", help="run the study on the bundled results and write a page")
    p.add_argument("--out", default="demo/index.html")
    p.set_defaults(run=cmd_demo)
    a = ap.parse_args(argv)
    try:
        return a.run(a)
    except BrokenPipeError:
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        return 0
    except (ValueError, OSError, EOFError) as e:
        print(f"matrixmin: {e}", file=sys.stderr)
        return 2
