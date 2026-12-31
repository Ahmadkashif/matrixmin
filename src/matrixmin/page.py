"""Write the demo page: a specimen drawer in which each beetle is one percent of the problems."""

import json
from pathlib import Path

LABELS = {"chrome": "Chrome", "edge": "Edge", "firefox": "Firefox", "safari": "Safari", "chrome-android": "Chrome on Android", "safari-previous": "Previous Safari"}


def beetles(counts, how_many=100):
    """Share out the beetles by which browsers show the problem, largest remainder first."""
    total = sum(counts.values())
    whole = {m: c * how_many // total for m, c in counts.items()}
    rest = sorted(counts, key=lambda m: -(counts[m] * how_many % total))
    for m in rest[: how_many - sum(whole.values())]:
        whole[m] += 1
    return [int(m) for m, c in sorted(whole.items(), key=lambda x: (-bin(int(x[0])).count("1"), int(x[0]))) for _ in range(c)]


def listed(names):
    names = [LABELS[n] for n in names]
    return ", ".join(names[:-1]) + " and " + names[-1] if len(names) > 1 else names[0]


def render(r):
    d, new = r["scores"]["december"], r["scores"]["december-new"]
    steps = "".join(
        f'<tr><th scope="row">{s["size"]}</th><td class="set">{listed(s["pick"]) if s["size"] < 6 else "All six"}</td><td class="n" data-l="caught in December">{s["december"]:.1%}</td><td class="n" data-l="taking the most failures">{s["rival"]:.1%}</td></tr>'
        for s in r["sizes"]
    )
    desk = r["desktop"]
    fair = desk["september, unsteady tests dropped"]["pairs"]
    values = {
        "DATA": json.dumps({"labels": list(LABELS.values()), "counts": r["december_counts"], "beetles": beetles(r["december_counts"]), "pick": [list(LABELS).index(n) for n in r["pick"]]}, separators=(",", ":")),
        "PICK": listed(r["pick"]),
        "PICKED": f"{d['pick']:.1%}",
        "JUNE": f"{r['scores']['june']['pick']:.1%}",
        "RIVAL": f"{d['rival']:.1%}",
        "MIDDLE": f"{d['middle']:.1%}",
        "NEW": f"{new['pick']:.1%}",
        "NEWN": f"{new['problems']:,}",
        "N": f"{d['problems']:,}",
        "TESTS": f"{d['compared']:,}",
        "STEPS": steps,
        "BROKEN": f"{desk['september']['chrome_only']:,}",
        "BADPAIR": f"{desk['september']['pairs']['firefox + safari']:.1%}",
        "BADBEST": f"{desk['september']['pairs']['chrome + safari']:.1%}",
        "FIXPAIR": f"{fair['firefox + safari']:.1%}",
        "FIXOTHER": f"{fair['chrome + safari']:.1%}",
        "FIVE": f"{r['without_old_safari']['december']:.1%}",
        "APART": f"{r['scores']['december-apart']['pick']:.1%}",
    }
    page = (Path(__file__).parent / "data" / "page.html").read_text(encoding="utf-8")
    for k, v in values.items():
        page = page.replace("{{" + k + "}}", v)
    return page
