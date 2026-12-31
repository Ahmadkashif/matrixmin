# Status

**State:** done.

**Tests, from a clean copy:** `uv run pytest` gives `23 passed in 3.57s`.

**Demo:** `uv run matrixmin demo` (about 3 to 6 seconds, offline).

| Criterion | Evidence |
|---|---|
| 1. Smallest set, exact | `test_search_matches_plain_brute_force` (60 random tables), `test_overlap_beats_most_failures`, `test_wpt_and_junit_files_and_repeats` |
| 2. Says what each browser adds | `test_pick_says_what_each_adds_and_would_add` |
| 3. Prices and kept browsers | `test_price_and_keep_change_the_answer` and the brute-force test |
| 4. Skips and unsteady tests | `test_a_repeat_that_passes_then_fails_is_not_a_pass`, `test_wpt_and_junit_files_and_repeats` |
| 5. Scores a named set | `test_score_on_other_results` |
| 6. Pick in June, score in December | 98.1% against 88.7%. `test_study_holds_later_and_beats_most_failures` |
| 7. Bad input gives one line | `test_bad_input_is_one_line` (12 cases), `test_too_many_browsers_is_refused` |

## Known gaps

- The bundled results are about web standards. No results from a real website's own tests were tried.
- On this data, adding the most helpful browser one at a time finds the same sets as the full search.
- The gain over "take the browsers with the most failures" goes away when the previous Safari is not in the list.
- JUnit files were tested only with small files made by hand.
- I found no licence statement for the result files themselves, only for the tests and the site's code.
