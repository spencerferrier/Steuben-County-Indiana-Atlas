# Lakes that changed

- `fetch.py` downloads today's lakes (US Geological Survey, 3D Hydrography Program, public domain) to `evidence/lakes/today-8m.png`.
- `change.py` compares them with the survey plats of 1831 and the 1880 atlas, writes `evidence/lakes/change.json`, and paints the three pictures the layer sandbox uses (1837, 1889, and 1904).
- `plate.py` and `print.cjs` make the plate, "Where the Water Moved", as a page that zooms and as a PDF of 24 by 18 inches.

The acres, sources, ground test, and open questions are in `research/steuben-lakes.md`. Pleasant Lake is included by local account. No written record of its drop is found yet.
