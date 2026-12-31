import json
import random
import re
import xml.etree.ElementTree as ET
from itertools import combinations

import pytest

from matrixmin import page, read, study
from matrixmin.cli import main
from matrixmin.core import Search, problems


def csv(tmp_path, text, name="r.csv"):
    p = tmp_path / name
    p.write_text(text)
    return str(p)


def test_search_matches_plain_brute_force():
    rng = random.Random(7)
    for _ in range(60):
        n = rng.randint(2, 6)
        names = [f"b{i}" for i in range(n)]
        rows = ["".join(rng.choice("pppab-") for _ in names) for _ in range(rng.randint(1, 60))]
        cost = {x: rng.randint(1, 5) for x in names}
        target = rng.choice([0.5, 0.8, 0.95, 1])
        real = [r for r in rows if "-" not in r and "p" in r and set(r) != {"p"}]
        s = Search(names, problems(rows)[0])
        assert s.total == len(real)

        def caught(c):
            return sum(any(r[names.index(x)] != "p" for x in c) for r in real)

        good = [c for k in range(1, n + 1) for c in combinations(names, k) if caught(c) >= target * len(real) - 1e-9]
        assert len(s.smallest(target)) == min(map(len, good))
        dear = s.smallest(target, cost)
        assert dear in good and sum(cost[x] for x in dear) == min(sum(cost[x] for x in c) for c in good)
        for c in good:
            assert s.caught(c) == caught(c)


def test_overlap_beats_most_failures():
    # b fails nearly everything a fails; c fails little, but nobody else finds it
    s = Search("abc", problems(["xxp"] * 9 + ["xpp"] + ["ppx"] * 3)[0])
    assert s.most_failures(2) == ("a", "b")
    assert s.best(2) == ("a", "c") and s.share("ac") == 1


def test_different_failures_can_count_apart():
    rows = ["aab", "abp", "aaa", "ppp"]
    assert problems(rows)[0].total() == 1
    assert problems(rows)[1:] == (4, 2)
    assert problems(rows, apart=True)[0] == {0b011: 1, 0b100: 1, 0b001: 1, 0b010: 1}


def test_pick_says_what_each_adds_and_would_add(tmp_path, capsys):
    f = csv(tmp_path, "test,chrome,firefox,safari\na,pass,fail,pass\nb,pass,pass,fail\nc,pass,pass,fail\nd,fail,pass,fail\ne,fail,fail,fail\nf,skip,fail,pass\ng,pass,pass,pass\n")
    assert main(["pick", f, "--target", "100"]) == 0
    out = capsys.readouterr().out
    assert "6 tests have a result in all 3" in out and "4 problems" in out and "1 tests fail everywhere" in out
    assert "2 of 3 browsers" in out
    assert re.search(r"safari\s+adds\s+3", out) and re.search(r"firefox\s+adds\s+1", out) and re.search(r"chrome\s+would add 0", out)


def test_price_and_keep_change_the_answer(tmp_path, capsys):
    f = csv(tmp_path, "test,chrome,firefox,safari\na,fail,pass,fail\nb,pass,fail,fail\n")
    main(["pick", f])
    assert "1 of 3" in capsys.readouterr().out
    main(["pick", f, "--price", "safari=5"])
    out = capsys.readouterr().out
    assert "2 of 3" in out and "safari             would add 0" in out
    main(["pick", f, "--keep", "chrome"])
    assert "2 of 3" in capsys.readouterr().out


def test_wpt_and_junit_files_and_repeats(tmp_path, capsys):
    ok, bad = {"s": "O", "c": [2, 2]}, {"s": "O", "c": [1, 2]}
    (tmp_path / "c1.json").write_text(json.dumps({"/a": bad, "/b": ok, "/c": ok, "/d": {"s": "S", "c": [0, 0]}}))
    (tmp_path / "c2.json").write_text(json.dumps({"/a": ok, "/b": ok, "/c": ok}))
    (tmp_path / "f.xml").write_text('<testsuites><testsuite><testcase name="/a"/><testcase name="/b"><failure/></testcase><testcase name="/c"><error/></testcase><testcase name="/d"><failure/></testcase><testcase name="/e"><skipped/></testcase></testsuite></testsuites>')
    got = read.results(tmp_path / "f.xml")
    assert got["/a"] == "p" and got["/b"] == ("fail",) and got["/e"] == "-"
    assert main(["pick", f"chrome={tmp_path}/c1.json", f"chrome={tmp_path}/c2.json", f"firefox={tmp_path}/f.xml"]) == 0
    out = capsys.readouterr().out
    assert "1 tests changed their mind" in out and "2 tests have a result in all 2" in out
    assert read.wpt_verdict({"s": "T", "c": [2, 2]}) != "p"  # a timeout is a failure even if every check passed
    assert read.wpt_verdict({"s": "PF", "c": [0, 0]}) == "-"


def test_a_repeat_that_passes_then_fails_is_not_a_pass():
    joined, shaky = read.steady([{"a": "p", "b": "-"}, {"a": ("fail",), "b": "p", "c": "p"}])
    assert joined == {"a": "-", "b": "p", "c": "p"} and shaky == 1


def test_score_on_other_results(tmp_path, capsys):
    f = csv(tmp_path, "test,a,b,c\n1,fail,pass,pass\n2,pass,fail,pass\n3,pass,fail,pass\n4,pass,pass,fail\n")
    assert main(["score", f, "--set", "a,c"]) == 0
    out = capsys.readouterr().out
    assert "a, c: 50.0%" in out and "Best set of the same size: a, b, 75.0%" in out


@pytest.mark.parametrize(
    "args",
    [["pick", "nofile.csv"], ["pick", "{same}"], ["pick", "{odd}"], ["pick", "{ok}", "--target", "0"], ["pick", "{ok}", "--price", "a=cheap"], ["pick", "{ok}", "--price", "zz=2"], ["pick", "{ok}", "--keep", "zz"], ["score", "{ok}", "--set", "zz"], ["score", "{ok}", "--set", ","], ["pick", "a={ok}", "b={ok}"], ["pick", "a={xml}", "b={xml}"], ["pick", "{empty}"]],
)
def test_bad_input_is_one_line(args, tmp_path, capsys):
    files = {
        "ok": csv(tmp_path, "test,a,b\n1,pass,fail\n", "ok.csv"), "same": csv(tmp_path, "test,a,b\n1,pass,pass\n", "same.csv"),
        "odd": csv(tmp_path, "test,a,b\n1,pass,maybe\n", "odd.csv"), "xml": csv(tmp_path, "<a><b></a>", "x.xml"), "empty": csv(tmp_path, "", "e.csv"),
    }  # fmt: skip
    assert main([a.format(**files) for a in args]) == 2
    err = capsys.readouterr().err
    assert err.startswith("matrixmin: ") and err.count("\n") == 1


def test_too_many_browsers_is_refused():
    with pytest.raises(ValueError, match="too many"):
        Search([str(i) for i in range(19)], {})


@pytest.fixture(scope="module")
def result():
    return study.study()


def test_study_holds_later_and_beats_most_failures(result):
    assert result["pick"] == ("firefox", "chrome-android", "safari-previous")
    d = result["scores"]["december"]
    assert d["pick"] > 0.95 and d["pick"] - d["rival"] > 0.08
    assert result["desktop"]["september"]["chrome_only"] == 2676


def test_demo_page_is_whole(result, tmp_path):
    text = page.render(result)
    assert "{{" not in text and not re.search(r'(src|href)=|url\(|@import|fetch\(', text)
    assert f"{result['scores']['december']['pick']:.1%}" in text
    assert len(page.beetles(result["december_counts"])) == 100
    ET.fromstring(re.search(r"<table>.*?</table>", text, re.S).group())
