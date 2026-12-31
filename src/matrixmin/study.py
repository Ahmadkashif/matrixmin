"""The bundled Web Platform Tests results, and the study made with them."""

import json
import lzma
from functools import lru_cache
from pathlib import Path

from .core import Search, problems

DATA = Path(__file__).parent / "data"
SIX = ["chrome", "edge", "firefox", "safari", "chrome-android", "safari-previous"]
DESKTOP = SIX[:4]


@lru_cache(1)
def bundle():
    """(run details, [(kind, test, {snapshot: letters})]); kind "s" has separate checks, "o" has one result."""
    meta = json.loads((DATA / "runs.json").read_text())
    out = []
    for line in lzma.decompress((DATA / "results.tsv.xz").read_bytes()).decode().splitlines():
        kind, test, *letters = line.split("\t")
        out.append((kind, test, dict(zip(meta["columns"], letters))))
    return meta, out


def search(snapshot, names=SIX, kinds="s", apart=False, keep=lambda test, rows: True):
    meta, tests = bundle()
    cols = [meta["columns"][snapshot].index(n) for n in names]
    counts, compared, everywhere = problems((r[snapshot] for k, t, r in tests if k in kinds and keep(t, r)), cols, apart)
    s = Search(names, counts)
    s.compared, s.everywhere = compared, everywhere
    return s


def new_since(old, names=SIX):
    """A filter that keeps only tests that were not already a problem in the older snapshot."""
    cols = [bundle()[0]["columns"][old].index(n) for n in names]

    def keep(test, rows):
        row = "".join(rows[old][i] for i in cols).replace("-", "")
        return not ("p" in row and set(row) - {"p"})

    return keep


def steady_chrome(test, rows):
    """September has a second Chrome run from four days earlier. Drop tests where the two runs disagree."""
    row, col = rows["september"], bundle()[0]["columns"]["september"].index
    return row[col("chrome-again")] in ("-", row[col("chrome")])


def stand_in(real, other, snapshot="december", kinds="s"):
    """Of the problems `real` shows against the other desktop browsers, how many does `other` show too?"""
    meta, tests = bundle()
    col = meta["columns"][snapshot].index
    rest = [col(n) for n in DESKTOP if n != real]
    both = shown = extra = 0
    for k, _, r in tests:
        row = r[snapshot]
        a, b, others = row[col(real)], row[col(other)], [row[i] for i in rest]
        if k not in kinds or "-" in (a, b, *others) or "p" not in others:
            continue
        shown += a != "p"
        both += a != "p" and b != "p"
        extra += a == "p" and b != "p"
    return {"shown": shown, "both": both, "extra": extra}


def study(target=0.95):
    """Pick on June, score later. Every number the README and the page show comes from here."""
    out = {"runs": bundle()[0]["runs"], "edited": bundle()[0]["edited"], "tests": len(bundle()[1]), "target": target}
    june = search("june")
    pick, size = june.smallest(target), len(june.smallest(target))
    rival = june.most_failures(size)
    out["pick"], out["rival"] = pick, rival
    views = {"june": june, "september": search("september"), "december": search("december")}
    views["september-new"] = search("september", keep=new_since("june"))
    views["december-new"] = search("december", keep=new_since("june"))
    views["december-all-tests"] = search("december", kinds="so")
    views["december-apart"] = search("december", apart=True)
    out["scores"] = {}
    for name, s in views.items():
        every = [s.share(c) for c in s.sets(size)]
        out["scores"][name] = {
            "compared": s.compared, "problems": s.total, "everywhere": s.everywhere,
            "pick": s.share(pick), "rival": s.share(rival), "best": every[0], "best_set": s.best(size),
            "middle": (every[(len(every) - 1) // 2] + every[len(every) // 2]) / 2, "worst": every[-1],
            "smallest": s.smallest(target),
        }  # fmt: skip
    later = views["december"]
    out["sizes"] = [{"size": k, "pick": june.best(k), "june": june.share(june.best(k)), "december": later.share(june.best(k)), "rival": later.share(june.most_failures(k)), "best": later.share(later.best(k))} for k in range(1, 7)]
    out["rival_needs"] = next(k for k in range(1, 7) if june.share(june.most_failures(k)) >= target)
    out["one_at_a_time"] = [sorted(june.one_at_a_time(k)) == sorted(june.best(k)) for k in range(1, 7)]
    keep = june.smallest(target, must=["chrome", "safari"])
    out["keeping"] = {"set": keep, "june": june.share(keep), "december": later.share(keep)}
    five = SIX[:5]
    early, late = search("june", five), search("december", five)
    out["without_old_safari"] = {"set": early.smallest(target), "rival": early.most_failures(3), "december": late.share(early.smallest(target)), "rival_december": late.share(early.most_failures(3))}
    out["order"] = later.order(pick)
    out["shows"] = {n: {"june": june.shows(n), "december": later.shows(n), "only": later.only(n)} for n in SIX}
    out["december_counts"] = {str(m): c for m, c in later.counts.items()}
    out["june_counts"] = {str(m): c for m, c in june.counts.items()}
    out["desktop"] = {}
    for name, s in {"june": search("june", DESKTOP), "september": search("september", DESKTOP), "september, unsteady tests dropped": search("september", DESKTOP, keep=steady_chrome), "december": search("december", DESKTOP)}.items():
        out["desktop"][name] = {"problems": s.total, "pairs": {" + ".join(c): s.share(c) for c in s.sets(2)}, "chrome_only": s.only("chrome")}
    out["stand_in"] = {f"{b} for {a}": stand_in(a, b) for a, b in (("safari", "webkitgtk"), ("safari", "safari-preview"), ("safari", "safari-previous"), ("firefox", "firefox-beta"), ("firefox", "firefox-android"), ("edge", "chrome"), ("chrome", "edge"))}
    return out
