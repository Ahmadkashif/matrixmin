# Spec

## User

A developer or tester who runs one test suite in several browsers, finds that slow, and already has the results of at least one full run.

## What it does

It reads the results, scores every possible set of browsers, and names the smallest or cheapest set that still shows a chosen share of the problems. A problem is a test that fails in at least one browser and passes in at least one other.

## Acceptance criteria

1. From wpt.fyi summary files, JUnit XML files or a CSV table, `pick` gives the smallest set that reaches the target. It matches a plain brute-force check on random tables.
2. It says what each chosen browser adds, and how much each browser left out would have added.
3. Prices per browser and browsers you must keep change the answer correctly.
4. Skipped or missing results never count as a pass or a fail. Repeated runs of one browser drop tests that changed their mind.
5. `score` measures a set you name on other results, so a choice can be checked on a later run.
6. The study picks on June 2026 results and scores on December 2026 results, next to the simple rule "take the browsers with the most failures".
7. Bad input gives one clear line, not a crash.

## Plan for the December score, written before those files were scored

- Six choices: Chrome, Edge, Firefox, Safari, Chrome on Android, and the previous major Safari.
- Tests with separate checks inside only. Tests with a single result are mostly screenshot comparisons, and the Android phone fails thousands of those that no other browser fails.
- Target 95%. Pick on June, then score that set on December, on all problems and on only those that were not problems in June.
- Rival: the same number of browsers, taken in order of most failures in June.
- June and September were looked at while building. The four desktop browsers' results from 17 December were seen while choosing the project, so December is not wholly unseen for them. The six-browser December table was not looked at.

## Out of scope

- Running any browser or any test.
- Saying which failures matter to real users, or how many people use a browser.
- Guessing about a browser that has no results.
