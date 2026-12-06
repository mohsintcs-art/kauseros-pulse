# Building AI Supply Chain Pulse 2.2

The live page is index.html at the repo root. It reads its data layers from data/ and the
filing scan from data.json, and carries a built-in copy of data.json as a last resort.

Monthly, after the re-score writes a new data.json. The private repo mohsintcs-art/kauseros-pulse-model
runs these steps on GitHub Actions on the first US business day of each month:

    python3 build/layers.py data.json data --release 2.2 --filings ../data.json
    python3 build/patch.py build/page.html index.html data.json prod

layers.py rebuilds market, scores, financing and manifest, and appends the month to data/history.json.
patch.py rebuilds index.html from the 2.1.1 template (build/page.html) plus v22.js, v22.css and the
frag_*.html files. The footer carries Substack and X links only.

Staging copy for review: same commands with `data.json staging/data --release 2.2-staging --filings ../../data.json`
and `build/page.html staging/index.html data.json staging`.

Fundamentals (data/fundamentals.json, data/co/) refresh on the 2nd of each month through
.github/workflows/monthly-fundamentals.yml. The capital-flow network (data/network.json) is
edited by hand from build/relationships.py.

## Model 3.1 (live since 6 Dec 2026)

- `data/scores3.json` is the live model layer. The private model repo writes it each month (`pipeline/run_model31.py`).
- `layers.py` reads it: bands at 24 and 15, history points tagged model 3.1, and a `scores3` entry in the manifest.
  `scores.json` keeps the retired model 2.1 for comparison and for company details.
- `patch.py` applies `m31.py` after the release 2.2 edits whenever the mode's data folder holds `scores3.json`
  (`data/` for prod, `staging/data/` for staging), and appends `v31.js`. Every edit in `m31.py` must match, or the build stops
  and the monthly run keeps the previous page.
- `layers.py --switch-model DATE` records a model change in the history layer. It was run once, for 2026-12-06.
