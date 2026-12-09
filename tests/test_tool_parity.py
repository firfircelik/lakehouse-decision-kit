"""Parity: tool/calc.js must give the same numbers as tco/calculator.py."""
import copy
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tco"))
import calculator as calc  # noqa: E402

NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(NODE is None, reason="node not installed")

PARAMS = yaml.safe_load((ROOT / "tco" / "parameters.yaml").read_text())
EXAMPLE = yaml.safe_load((ROOT / "tco" / "examples" / "example-inputs.yaml").read_text())
META = {"paths": list(PARAMS["meta"]["paths"]), "scenarios": list(PARAMS["scenarios"])}


def run_node(inputs, pct, skip):
    payload = json.dumps({"inputs": inputs, "meta": META, "pct": pct, "skip": skip})
    out = subprocess.run([NODE, str(ROOT / "tool" / "parity_cli.js")], input=payload,
                         capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def normalise(obj):
    """JSON round trip so int keys (growth months) compare as strings."""
    return json.loads(json.dumps(obj))


def assert_close(a, b, path="$"):
    if isinstance(a, dict):
        assert set(a) == set(b), f"{path}: keys differ {set(a) ^ set(b)}"
        for k in a:
            assert_close(a[k], b[k], f"{path}.{k}")
    elif isinstance(a, list):
        assert len(a) == len(b), path
        for i, (x, y) in enumerate(zip(a, b)):
            assert_close(x, y, f"{path}[{i}]")
    elif isinstance(a, (int, float)) and not isinstance(a, bool):
        assert b == pytest.approx(a, rel=1e-9, abs=1e-9), f"{path}: {a} vs {b}"
    else:
        assert a == b, f"{path}: {a!r} vs {b!r}"


@pytest.mark.parametrize("pct", [10, 20])
def test_example_parity(pct):
    js = run_node(EXAMPLE, pct, False)
    assert_close(normalise(calc.compute_all(EXAMPLE, PARAMS)), js["compute_all"])
    assert_close(normalise(calc.sensitivity(EXAMPLE, PARAMS, pct)), js["sensitivity"])
    assert_close(normalise(calc.growth_projection(EXAMPLE, PARAMS)), js["growth"])


def test_skip_incomplete_parity():
    inputs = copy.deepcopy(EXAMPLE)
    first = sorted(inputs["paths"])[0]
    del inputs["paths"][first]["storage"]
    js = run_node(inputs, 15, True)
    py = normalise(calc.compute_all(inputs, PARAMS, skip_incomplete=True))
    assert_close(py, js["compute_all"])
    assert first in js["compute_all"]["skipped"]


def test_score_parity():
    import csv
    with open(ROOT / "scoring" / "scorecard.csv", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    weights = {r["criterion_id"]: float(r["proposed_weight"]) for r in rows}
    expected = {}
    for r in rows:
        e = expected.setdefault(r["path_id"], [0.0, 0.0])
        if r["score_1_to_5"].isdigit():
            e[0] += weights[r["criterion_id"]] * int(r["score_1_to_5"])
            e[1] += weights[r["criterion_id"]]
    script = (
        "global.window={};require(process.argv[1]+'/tool/data.js');"
        "const K=require(process.argv[1]+'/tool/calc.js');const D=window.DECISION_KIT_DATA;"
        "const w={};for(const r of D.scorecard)w[r.criterion_id]=r.proposed_weight;"
        "process.stdout.write(JSON.stringify(K.scorePaths(D.scorecard,w,{B:'test'})));"
    )
    out = json.loads(subprocess.run([NODE, "-e", script, str(ROOT)], capture_output=True,
                                    text=True, check=True).stdout)
    assert out["weights_ok"]
    for p, (score, cov) in expected.items():
        assert out["paths"][p]["weight_coverage"] == pytest.approx(cov)
        if p == "B":
            assert out["paths"][p]["vetoed"] and out["paths"][p]["weighted_score"] is None
        else:
            assert out["paths"][p]["weighted_score"] == pytest.approx(score)
