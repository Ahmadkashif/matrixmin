# Data and licences

## Web Platform Tests results

- **Dataset:** summary files of public test runs, from https://wpt.fyi/. The list of runs comes from https://wpt.fyi/api/runs and each file from the address in its `results_url`.
- **Licence of the tests:** "The 3-Clause BSD License", https://github.com/web-platform-tests/wpt/blob/master/LICENSE.md. The wpt.fyi code uses the same licence, https://github.com/web-platform-tests/wpt.fyi/blob/main/LICENSE.
- **Licence of the result files:** I found no separate statement. The table here holds test names from the BSD-licensed suite and one letter per browser for pass or fail.
- **Fetched:** 2026-12-31, by `scripts/fetch.py`, one file at a time with a pause between them. No account or key. wpt.fyi has no robots.txt (it answers 404).
- **In this repo:** `src/matrixmin/data/results.tsv.xz` (0.7 MB), a packed table made by `scripts/pack.py`, and `runs.json`, which lists every run with its address. The original files are not in the repo.
- **No personal data.**

Runs used:

| Snapshot, browser | Version | System | Date | Test files at |
|---|---|---|---|---|
| june, chrome | 149.0.7827.54 | linux 22.04 | 2026-06-07 | 9bbd6235e4 |
| june, edge | 149.0.4022.52 | win 10.0 | 2026-06-08 | 1c48107720 |
| june, firefox | 151.0.3 | linux 22.04 | 2026-06-07 | 9bbd6235e4 |
| june, safari | 26.5 | mac 26.5 | 2026-06-07 | 9bbd6235e4 |
| june, chrome-android | 149.0.7827.59 | android 15 | 2026-06-07 | 63a3c259d8 |
| september, chrome | 153.0.8010.52 | linux 22.04 | 2026-09-20 | bc93a431dd |
| september, edge | 153.0.4234.48 | win 10.0 | 2026-09-20 | bc93a431dd |
| september, firefox | 156.0 | linux 22.04 | 2026-09-20 | bc93a431dd |
| september, safari | 27.0 | mac 27.0 | 2026-09-20 | bc93a431dd |
| september, chrome-android | 153.0.8010.47 | android 15 | 2026-09-16 | 2c948ca7cd |
| december, chrome | 159.0.8154.112 | linux 22.04 | 2026-12-18 | 378208ebc4 |
| december, edge | 159.0.4402.72 | win 11.26100 | 2026-12-19 | 6b199f22bf |
| december, firefox | 162.0.1 | linux 22.04 | 2026-12-18 | 378208ebc4 |
| december, safari | 27.3 | mac 27.30 | 2026-12-18 | 378208ebc4 |
| december, chrome-android | 160.0.8195.60 | android 15 | 2026-12-18 | 87cad1c4fe |
| june, safari-previous | 18.6 | mac 15.6 | 2025-09-10 | 7b8cf4a0bc |
| september, safari-previous | 26.6 | mac 26.6 | 2026-09-16 | 39371374c6 |
| december, safari-previous | 26.6 | mac 26.6 | 2026-09-16 | 39371374c6 |
| december, webkitgtk | 2.54.4 | linux 22.04 | 2026-12-21 | d581171fe9 |
| december, firefox-android | 164.0a1-nightly | android 14 | 2026-12-18 | 378208ebc4 |
| december, safari-preview | 259 preview | mac 27.30 | 2026-12-18 | b9ac1bb451 |
| december, firefox-beta | 163.0b5 | linux 22.04 | 2026-12-18 | 378208ebc4 |
| june, chrome-then | 140.0.7339.82 | linux 22.04 | 2025-09-10 | 7b8cf4a0bc |
| december, chrome-then | 153.0.8010.47 | linux 22.04 | 2026-09-16 | 39371374c6 |

"chrome-then" is Chrome on the same test files as the older Safari run. It is used to drop tests that were edited in between.

Licence text that covers the test names:

The 3-Clause BSD License

Copyright © web-platform-tests contributors

Redistribution and use in source and binary forms, with or without modification, are permitted provided that the following conditions are met:

1. Redistributions of source code must retain the above copyright notice, this list of conditions and the following disclaimer.
2. Redistributions in binary form must reproduce the above copyright notice, this list of conditions and the following disclaimer in the documentation and/or other materials provided with the distribution.
3. Neither the name of the copyright holder nor the names of its contributors may be used to endorse or promote products derived from this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
