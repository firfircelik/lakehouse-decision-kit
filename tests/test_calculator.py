"""Tests for tco/calculator.py using the illustrative (fake) example inputs."""
import copy
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tco"))

import calculator  # noqa: E402

EXAMPLE = ROOT / "tco" / "examples" / "example-inputs.yaml"
PARAMS = ROOT / "tco" / "parameters.yaml"


@pytest.fixture
def inputs():
    return yaml.safe_load(EXAMPLE.read_text())


@pytest.fixture
def params():
    return yaml.safe_load(PARAMS.read_text())


def test_example_is_labelled_fake(inputs):
    assert inputs["label"] == "illustrative inputs, not real prices"
    assert "NOT REAL PRICES" in EXAMPLE.read_text()


def test_path_a_hand_calculation(inputs, params):
    res = calculator.compute_all(inputs, params)["results"]["A"]
    items = res["items_per_year"]
    # compute = 3 * (300/3 + 10*1) + 20
    assert items["compute"] == pytest.approx(350)
    # storage = 10 * 3 * 2 / 3
    assert items["storage"] == pytest.approx(20)
    assert items["operations"] == pytest.approx(500)
    recurring = 350 + 20 + 50 + 10 + 500 + 0
    expected = sum(recurring / 1.1 ** t for t in (1, 2, 3)) + 50 / 1.1
    assert res["tco"] == pytest.approx(expected)


def test_path_c_sums_workloads_and_subtracts_discount(inputs, params):
    items = calculator.compute_all(inputs, params)["results"]["C"]["items_per_year"]
    assert items["compute"] == pytest.approx(2 * 100 * 1 + 1 * 50 * 2 + 100 * 1)
    assert items["license_or_capacity"] == pytest.approx(-10)


def test_all_five_paths_computed(inputs, params):
    assert set(calculator.compute_all(inputs, params)["results"]) == {"A", "B", "C", "D", "E"}


def test_missing_input_raises_with_key_name(inputs, params):
    bad = copy.deepcopy(inputs)
    del bad["paths"]["B"]["compute"]["price_per_cu_hour"]
    with pytest.raises(calculator.InputError, match="compute.price_per_cu_hour"):
        calculator.compute_all(bad, params)


def test_missing_input_skipped_when_asked(inputs, params):
    bad = copy.deepcopy(inputs)
    bad["paths"]["D"]["storage"]["gb"] = None
    out = calculator.compute_all(bad, params, skip_incomplete=True)
    assert "D" not in out["results"]
    assert out["skipped"]["D"] == ["storage.gb"]


def test_missing_shared_input_raises(inputs, params):
    bad = copy.deepcopy(inputs)
    del bad["shared"]["discount_rate"]
    with pytest.raises(calculator.InputError, match="discount_rate"):
        calculator.compute_all(bad, params)


def test_non_numeric_and_negative_rejected(inputs, params):
    bad = copy.deepcopy(inputs)
    bad["paths"]["E"]["compute"]["price_per_tib"] = "cheap"
    with pytest.raises(calculator.InputError, match="expected a number"):
        calculator.compute_all(bad, params)
    bad["paths"]["E"]["compute"]["price_per_tib"] = -1
    with pytest.raises(calculator.InputError, match="negative"):
        calculator.compute_all(bad, params)


def test_unknown_path_and_scenario_rejected(inputs, params):
    bad = copy.deepcopy(inputs)
    bad["paths"]["Z"] = {}
    with pytest.raises(calculator.InputError, match="unknown path"):
        calculator.compute_all(bad, params)
    bad = copy.deepcopy(inputs)
    bad["scenario"] = "huge"
    with pytest.raises(calculator.InputError, match="scenario"):
        calculator.compute_all(bad, params)


def test_sensitivity_moves_in_expected_direction(inputs, params):
    out = calculator.sensitivity(inputs, params, 20)["paths"]
    for path_id, d in out.items():
        for name, row in d["variations"].items():
            assert row["minus"] <= d["base"] <= row["plus"], (path_id, name)
    a_ops = out["A"]["variations"]["ops_fte_ratio"]
    delta_per_year = 0.5 * 0.2 * 1000
    assert a_ops["plus"] - out["A"]["base"] == pytest.approx(delta_per_year * sum(1 / 1.1 ** t for t in (1, 2, 3)))


def test_sensitivity_does_not_mutate_inputs(inputs, params):
    before = copy.deepcopy(inputs)
    calculator.sensitivity(inputs, params, 10)
    assert inputs == before


def test_cli_exit_codes(tmp_path, capsys):
    assert calculator.main([str(EXAMPLE)]) == 0
    assert "not a quote" in capsys.readouterr().out
    broken = tmp_path / "broken.yaml"
    broken.write_text("shared: {}\npaths: {A: {}}\n")
    assert calculator.main([str(broken)]) == 2
    assert "missing shared inputs" in capsys.readouterr().err


def test_growth_projection_hand_calculation(inputs, params):
    out = calculator.growth_projection(inputs, params)
    a = out["paths"]["A"]
    # A: compute 350 + storage 20 grow at 2%/month; license 50, network 10, ops 500, support 0 flat
    growing, flat = 370, 560
    assert a["run_rate_month_0"] == pytest.approx(930)
    for m in (12, 24, 36):
        assert a["run_rate"][m] == pytest.approx(flat + growing * 1.02 ** m)
    expected_12 = sum((flat + growing * 1.02 ** m) / 12 for m in range(12)) + 50
    assert a["cumulative"][12] == pytest.approx(expected_12)


def test_zero_growth_is_flat(inputs, params):
    inputs["growth"]["monthly_growth_pct"] = 0
    a = calculator.growth_projection(inputs, params)["paths"]["A"]
    assert a["run_rate"][36] == pytest.approx(930)
    assert a["cumulative"][36] == pytest.approx(930 * 3 + 50)


def test_growth_requires_explicit_inputs(inputs, params):
    for key in ("monthly_growth_pct", "applies_to"):
        bad = copy.deepcopy(inputs)
        del bad["growth"][key]
        with pytest.raises(calculator.InputError, match=key):
            calculator.growth_projection(bad, params)
    bad = copy.deepcopy(inputs)
    del bad["growth"]
    with pytest.raises(calculator.InputError, match="growth"):
        calculator.growth_projection(bad, params)


def test_growth_rejects_bad_values(inputs, params):
    bad = copy.deepcopy(inputs)
    bad["growth"]["applies_to"] = ["operations"]
    with pytest.raises(calculator.InputError, match="unknown items"):
        calculator.growth_projection(bad, params)
    bad["growth"]["applies_to"] = ["compute"]
    bad["growth"]["monthly_growth_pct"] = "fast"
    with pytest.raises(calculator.InputError, match="expected a number"):
        calculator.growth_projection(bad, params)


def test_tco_ignores_growth_block(inputs, params):
    with_growth = calculator.compute_all(inputs, params)["results"]["A"]["tco"]
    del inputs["growth"]
    assert calculator.compute_all(inputs, params)["results"]["A"]["tco"] == pytest.approx(with_growth)


def test_cli_growth_mode(capsys):
    assert calculator.main([str(EXAMPLE), "--growth"]) == 0
    assert "month 36" in capsys.readouterr().out
