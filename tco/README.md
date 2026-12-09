# TCO calculator

`calculator.py` implements the formulas in [../docs/tco.md](../docs/tco.md). It needs Python 3.9+ and PyYAML.

```
pip install pyyaml pytest
python3 tco/calculator.py tco/examples/example-inputs.yaml
python3 tco/calculator.py tco/examples/example-inputs.yaml --sensitivity 20
python3 tco/calculator.py tco/examples/example-inputs.yaml --growth
python3 tco/calculator.py my-inputs.yaml --skip-incomplete
python3 -m pytest -q tests
```

- `parameters.yaml` gives the path ids, the scenario names and the price unit sources. The calculator checks your inputs against it.
- Your inputs file holds every number. Copy `examples/example-inputs.yaml` and replace all values. The example values are made up and labelled "illustrative inputs, not real prices".
- There are no defaults. A missing input stops the run with the exact key name. With `--skip-incomplete` the path is skipped and listed instead. If an item does not apply, write `0` explicitly.
- `--sensitivity PCT` moves the utilisation inputs (nodes, capacity hours, DBU hours, scanned TB, RPU, slot and DCU hours) and the ops FTE ratio by plus and minus PCT percent, one group at a time, and prints the discounted TCO for each.
- `--growth` needs a `growth` block with `monthly_growth_pct` and `applies_to` (any of compute, storage, network). Both are required; there is no default rate. It prints the yearly run-rate at months 12, 24 and 36 (listed items grow by (1 + g)^m, the rest stays flat) and the undiscounted cumulative cost up to each month, with migration added once.
- The discounted TCO (default mode) keeps recurring costs constant per year and ignores the growth block. Migration is counted once, in year 1.
- Output is an example calculation from your inputs. It is not a quote, an offer or a measurement.
