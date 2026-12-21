"""The UI service layer must return exactly what the original backend returns."""
import numpy as np
import pandas as pd
import pytest

from src.data_loader import load_census, load_official_estimates
from src.error_analysis import backward_next_term
from src.experiments import JULY_OFFSET, annual_estimates, extrapolation_study
from src.exponential import fit_exponential
from src.newton import newton_backward, newton_forward, newton_local
from src.spline import spline_estimate
from ui import services as svc
from ui.paths import ROOT

YEARS, POP = load_census()


@pytest.mark.parametrize("degree", range(1, 8))
@pytest.mark.parametrize("year", [1951, 1985, 2004, 2019])
@pytest.mark.parametrize("ref", ["April 1", "July 1"])
def test_local_newton_matches_backend(degree, year, ref):
    x = year + (0.25 if ref == "July 1" else 0.0)
    expected = newton_local(YEARS, POP, x, degree)[0][0]
    est = svc.calculate("newton_local", year, ref, degree=degree)
    assert est.value == expected
    assert est.degree == degree and len(est.window_years) == degree + 1


def test_forward_and_backward_match_backend_for_every_window():
    for degree in range(1, 8):
        for start in svc.valid_forward_starts(degree):
            est = svc.calculate("newton_forward", 1975, "July 1", degree=degree, start=start)
            assert est.value == float(newton_forward(YEARS, POP, 1975.25, start=start,
                                                     degree=degree))
        for end in svc.valid_backward_ends(degree):
            est = svc.calculate("newton_backward", 1975, "July 1", degree=degree, end=end)
            assert est.value == float(newton_backward(YEARS, POP, 1975.25, end=end,
                                                      degree=degree))


def test_spline_and_exponential_match_backend():
    x = 1993 + JULY_OFFSET
    assert svc.calculate("spline_not_a_knot", 1993, "July 1").value == float(
        spline_estimate(YEARS, POP, x, "not-a-knot"))
    assert svc.calculate("spline_natural", 1993, "July 1").value == float(
        spline_estimate(YEARS, POP, x, "natural"))
    assert svc.calculate("exponential", 1993, "July 1").value == float(
        fit_exponential(YEARS, POP)(x))


def test_july_first_uses_quarter_year_offset():
    assert svc.x_value(1985, "April 1") == 1985.0
    assert svc.x_value(1985, "July 1") == 1985.25
    est = svc.calculate("newton_local", 1985, "July 1", degree=3)
    assert est.x == 1985.25
    assert est.value == newton_local(YEARS, POP, 1985.25, 3)[0][0]
    assert est.value != svc.calculate("newton_local", 1985, "April 1", degree=3).value


def test_known_value_matches_saved_annual_estimates():
    saved = pd.read_csv(ROOT / "results" / "annual_estimates.csv").set_index("year")
    est = svc.calculate("newton_local", 1985, "April 1", degree=3)
    assert est.value == pytest.approx(saved.loc[1985, "newton_estimate"], rel=0, abs=1e-6)
    assert svc.fmt_pop(est.value) == "237,041,704"


def test_classification():
    assert svc.calculate("newton_local", 1985, "April 1", degree=3).classification == \
        "interpolation"
    node = svc.calculate("newton_local", 1990, "April 1", degree=3)
    assert node.classification == "census count" and node.census_count == POP[4]
    assert node.value == pytest.approx(POP[4])
    # July 1, 2020 is already past the last census (April 1, 2020).
    assert svc.calculate("newton_local", 2020, "July 1", degree=2).is_extrapolation
    assert svc.calculate("spline_natural", 2023, "April 1").classification == "extrapolation"
    outside = svc.calculate("newton_forward", 1995, "April 1", degree=1, start=0)
    assert outside.classification == "outside window" and not outside.is_extrapolation


def test_next_term_and_differences_come_from_backend():
    est = svc.calculate("newton_backward", 2025, "July 1", degree=3, end=7)
    assert est.next_term == backward_next_term(YEARS, POP, 2025.25, 7, 3)
    assert list(est.differences["Value"]) == pytest.approx(
        [POP[7], POP[7] - POP[6], (POP[7] - POP[6]) - (POP[6] - POP[5]),
         est.differences["Value"].iloc[3]])
    assert est.position == pytest.approx(0.525)


@pytest.mark.parametrize("year", [1949, 2026, 1985.5, "abc", None])
def test_invalid_year_rejected(year):
    with pytest.raises(svc.InputError):
        svc.calculate("newton_local", year, "April 1", degree=3)


@pytest.mark.parametrize("degree", [0, 8, 2.5, None])
def test_invalid_degree_rejected(degree):
    with pytest.raises(svc.InputError):
        svc.calculate("newton_local", 1985, "April 1", degree=degree)


def test_invalid_window_and_inputs_rejected():
    with pytest.raises(svc.InputError):
        svc.calculate("newton_forward", 1985, "April 1", degree=3, start=5)   # 5+3 > 7
    with pytest.raises(svc.InputError):
        svc.calculate("newton_backward", 1985, "April 1", degree=4, end=2)    # 2-4 < 0
    with pytest.raises(svc.InputError):
        svc.calculate("newton_local", 1985, "June 1", degree=3)
    with pytest.raises(svc.InputError):
        svc.calculate("lagrange", 1985, "April 1", degree=3)
    with pytest.raises(svc.InputError):
        svc.extrapolation(2030)


def test_extrapolation_equals_saved_results():
    saved = pd.read_csv(ROOT / "results" / "extrapolation_results.csv")
    for target in svc.EXTRAPOLATION_TARGETS:
        live = svc.extrapolation(target).reset_index(drop=True)
        ref = saved[saved["target_year"] == target].reset_index(drop=True)
        pd.testing.assert_frame_equal(live, ref, check_dtype=False, rtol=1e-12)


def test_saved_annual_estimates_unchanged_by_ui():
    saved = pd.read_csv(ROOT / "results" / "annual_estimates.csv")
    live = annual_estimates(YEARS, POP, degree=3)
    assert np.allclose(saved["newton_estimate"], live["newton_estimate"], rtol=0, atol=1e-6)


def test_compare_methods_errors_only_for_july():
    july = svc.compare_methods(1995, "July 1")
    official = load_official_estimates().set_index("year").loc[1995, "population"]
    assert len(july) == 7
    assert np.allclose(july["Signed error"], july["Estimated population"] - official)
    base = july.loc[july["Method"] == "Newton local, degree 3", "Difference from baseline"]
    assert float(base.iloc[0]) == 0.0
    april = svc.compare_methods(1995, "April 1")
    assert "Signed error" not in april.columns


def test_compare_methods_degree7_uses_all_censuses():
    df = svc.compare_methods(1995, "July 1").set_index("Method")
    assert df.loc["Newton, degree 7 (all 8 censuses)", "Estimated population"] == float(
        newton_forward(YEARS, POP, 1995.25))


def test_missing_and_empty_result_files(tmp_path, monkeypatch):
    monkeypatch.setenv("PIS_RESULTS_DIR", str(tmp_path))
    with pytest.raises(svc.ResultFileError, match="not found"):
        svc.load_result("coarse_grid_summary.csv")
    (tmp_path / "empty.csv").write_text("")
    with pytest.raises(svc.ResultFileError, match="empty"):
        svc.load_result("empty.csv")
    (tmp_path / "header.csv").write_text("a,b\n")
    with pytest.raises(svc.ResultFileError, match="no rows"):
        svc.load_result("header.csv")


def test_extrapolation_study_wrapper_is_the_backend():
    off = load_official_estimates()
    pd.testing.assert_frame_equal(svc.extrapolation(2023),
                                  extrapolation_study(YEARS, POP, off, targets=(2023,)))
