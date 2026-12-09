# Client-side tool

A static HTML and JavaScript version of the kit: weights, vetoes, scorecard results with evidence tags, and the TCO calculator (base, sensitivity, growth).

- **No backend, no tracking, no network requests.** A Content Security Policy in `index.html` blocks outbound connections.
- **Same logic as `tco/calculator.py`.** `calc.js` mirrors it; `tests/test_tool_parity.py` runs both on the example inputs and compares every number (relative tolerance 1e-9).
- **Data is generated.** `data.js` is built from `scoring/scorecard.csv`, `tco/parameters.yaml` and the example inputs by `python3 tool/build_data.py`. Re-run it after changing those files.
- **Scores are documented capability, TBD cells are not counted.** The result table shows weight coverage next to each score so a path with fewer scored cells is not mistaken for a weaker one.
- **TCO output is an example calculation from your inputs, not a quote.** The "load example" button fills fake numbers.

Run locally by opening `tool/index.html` in a browser (no server needed). It is not deployed anywhere yet.

| File | Role |
|---|---|
| index.html | Page and styles |
| app.js | UI wiring |
| calc.js | Calculation logic (browser and Node) |
| data.js | Generated data |
| build_data.py | Generates data.js |
| parity_cli.js | Node helper used by the parity test |

## Demo deployment

GitHub Pages demo: https://firfircelik.github.io/lakehouse-decision-kit/

The demo is published from the `gh-pages` branch, which holds the contents of this folder at its root plus an empty `.nojekyll`. It does not update automatically: after changing this folder, run `python3 tool/build_data.py`, copy the contents of `tool/` to the root of `gh-pages`, and push `gh-pages`.
