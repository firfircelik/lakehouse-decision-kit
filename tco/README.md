# TCO calculator

`calculator.py` implements the formulas in [../docs/tco.md](../docs/tco.md). It needs Python 3.9+ and PyYAML.

```
pip install pyyaml pytest
python3 tco/calculator.py tco/examples/example-inputs.yaml
python3 tco/calculator.py tco/examples/example-inputs.yaml --sensitivity 20
python3 tco/calculator.py my-inputs.yaml --skip-incomplete
python3 -m pytest -q tests
```

- `parameters.yaml` gives the path ids, the scenario names and the price unit sources. The calculator checks your inputs against it.
- Your inputs file holds every number. Copy `examples/example-inputs.yaml` and replace all values. The example values are made up and labelled "illustrative inputs, not real prices".
- There are no defaults. A missing input stops the run with the exact key name. With `--skip-incomplete` the path is skipped and listed instead. If an item does not apply, write `0` explicitly.
- `--sensitivity PCT` moves the utilisation inputs (nodes, capacity hours, DBU hours, scanned TB, RPU, slot and DCU hours) and the ops FTE ratio by plus and minus PCT percent, one group at a time, and prints the discounted TCO for each.
- Migration is counted once, in year 1. Recurring costs are constant per year. Data growth is not modelled yet.
- Output is an example calculation from your inputs. It is not a quote, an offer or a measurement.
