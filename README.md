# matrixmin

Testing a website in every browser takes a long time, and many browsers fail the same tests. matrixmin reads results you already have and finds the smallest set of browsers that still shows the problems.

![A specimen drawer of 100 beetles. With Firefox, Chrome on Android and the previous Safari switched on, 98 are caught.](demo/screenshot.png)

On real public results, it chose three of six browsers in June 2026. In December those three caught **98.1%** of the problems. Taking the three browsers with the most failures caught 88.7%.

## Quick start

```sh
uv run matrixmin demo      # real bundled results, offline, writes demo/index.html
uv run pytest
```

With your own results, give one file per browser (JUnit XML or a wpt.fyi summary file):

```sh
uv run matrixmin pick chrome=chrome.xml firefox=firefox.xml safari=safari.xml --target 95
```

Or one CSV table with a `test` column, a column per browser, and `pass`, `fail` or `skip` in each cell:

```sh
uv run matrixmin pick results.csv --price safari=3 --keep chrome
uv run matrixmin score next-month.csv --set chrome,safari
```

- `--price` says what a browser costs you. The answer is then the cheapest set. Other browsers cost 1.
- `--keep` names browsers that must stay in.
- `--apart` counts different failures of one test as different problems.
- Give the same browser twice (`chrome=monday.xml chrome=tuesday.xml`) to drop tests that changed between runs.
- `score` measures a set you name, so you can check an old choice on new results.

## How it works

A problem is a test that fails in at least one browser and passes in at least one other. A set catches a problem when any browser in it fails that test. Tests that fail everywhere are left out, because any browser finds them.

matrixmin counts the problems by which browsers show them, then scores every possible set. Nothing is estimated, so no smaller set reaches the target on those results. It handles up to 18 browsers. It is plain counting; no model is used.

## Measured results

The data is the public Web Platform Tests results for six choices: Chrome, Edge, Firefox, Safari, Chrome on Android, and the previous major Safari. The set was picked on June 2026 results for a 95% target.

| Share of problems caught | June (picked here) | September | December |
|---|---|---|---|
| **Firefox, Chrome on Android, previous Safari** | 97.5% | 96.0% | **98.1%** |
| Three browsers with the most failures in June | 89.5% | 86.6% | 88.7% |
| Middle of all sets of three | 84.1% | 83.7% | 85.0% |
| Best possible three | 97.5% | 96.0% | 98.1% |
| Problems | 11,471 | 13,731 | 12,824 |

- **New problems only.** Most problems in December were already there in June. Among the 2,059 that were not, the three caught 97.2% and the simple rule 95.5%. In September the figures were 86.2% and 83.4% of 2,088, and another set would have caught 95.2%.
- **The full search did not beat a careful simple method here.** Adding the most helpful browser one at a time finds the same sets at every size.
- **The gain over "most failures" comes from overlap.** That rule picks two versions of Safari that fail the same tests. Without the previous Safari in the list, both methods pick Firefox, Safari and Chrome on Android, which catch 97.8% in December.
- **Different failures counted apart:** the three catch 92.7%, and a fourth browser is needed for 95%.
- **With single-result tests included:** the three catch 98.5% of 26,812 problems in December.
- **Keeping both Chrome and Safari:** five of the six are needed for 95%.

**One broken run can change the answer.** On 20 September, desktop Chrome failed 2,676 tests that no other desktop browser failed, and 2,357 of them had passed four days earlier. With that run, Chrome and Safari look like the best desktop pair (90.9%, against 83.2% for Firefox and Safari). With both Chrome runs given, the changed tests are dropped and Firefox and Safari lead again (93.3% against 89.0%).

June and September were looked at while building. The plan for December was written first (`docs/SPEC.md`), and December was scored once. The desktop results from 17 December had been seen earlier, while choosing the project; the six-browser table had not.

Run `python scripts/study.py` to work out these numbers again.

## Limits

- "Caught" means a chosen browser fails the same test. It may fail for a different reason.
- Web Platform Tests check web standards. They say little about which browsers matter for your site, so use your own results.
- It doesn't know how many people use each browser. The answer above leaves out desktop Chrome because it adds little, not because it is safe to ignore. Use `--keep` for browsers you can't skip.
- A choice gets old. Score it again on a full run from time to time.
- The previous Safari ran older copies of the tests. Tests whose number of checks changed since then are dropped (1,556 to 3,061 per snapshot), but smaller edits can slip through. September and December share that one Safari run.
- Only tests with a result in all six are compared. Chrome on Android and the previous Safari in June don't run the JavaScript language tests, so those are out.
- Tests with one result, mostly screenshot comparisons, are left out of the headline. The Android phone fails thousands of them that no other browser fails.

## Data

Web Platform Tests results from [wpt.fyi](https://wpt.fyi/). The tests are under the 3-Clause BSD License. See [DATA_LICENSES.md](DATA_LICENSES.md). The code is under the MIT licence.
