"""Streamlit UI tests with streamlit.testing.v1.AppTest (no browser needed)."""
from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

from src.data_loader import load_census  # noqa: E402
from src.newton import newton_backward, newton_local  # noqa: E402
from ui import services as svc  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
APP = str(ROOT / "app.py")
PAGES = sorted(str(p.relative_to(ROOT)) for p in (ROOT / "pages").glob("*.py"))
YEARS, POP = load_census()
TIMEOUT = 120


def app_on(page=None):
    at = AppTest.from_file(APP, default_timeout=TIMEOUT).run()
    assert not at.exception
    if page:
        at.switch_page(page).run()
    return at


def texts(at):
    parts = [m.value for m in at.markdown] + [w.value for w in at.warning]
    parts += [i.value for i in at.info] + [c.value for c in at.caption]
    return "\n".join(str(p) for p in parts)


def test_eight_pages_exist():
    assert len(PAGES) == 8


def test_dashboard_loads_with_dataset_values():
    at = app_on()
    labels = {m.label: m.value for m in at.metric}
    assert labels["Census observations"] == str(len(YEARS))
    assert labels["First census"] == str(int(YEARS[0]))
    assert labels["Last census"] == str(int(YEARS[-1]))
    assert labels["Census spacing h"] == "10 years"
    assert labels["Numerical methods"] == "6"


@pytest.mark.parametrize("page", PAGES)
def test_every_page_loads_without_errors(page):
    at = app_on(page)
    assert not at.exception, at.exception
    assert not at.error, [e.value for e in at.error]


def calculate(at, year, ref, method, degree=None, **window):
    at.number_input(key="calc_year").set_value(year)
    at.button_group(key="calc_ref").set_value(ref)
    at.selectbox(key="calc_method").set_value(method)
    at.run()
    if degree is not None:
        at.slider(key="calc_degree").set_value(degree).run()
    for key, value in window.items():
        at.selectbox(key=f"calc_{key}_{degree}").set_value(value).run()
    at.button(key="calc_run").click().run()
    assert not at.exception
    return at


@pytest.mark.parametrize("degree", [1, 3, 5, 7])
def test_calculator_matches_backend_for_each_degree(degree):
    at = calculate(app_on("pages/2_Interpolation_Calculator.py"), 1985, "April 1",
                   "newton_local", degree)
    expected = newton_local(YEARS, POP, 1985.0, degree)[0][0]
    est = at.session_state["calc_result"]
    assert est.value == expected
    assert svc.fmt_pop(expected) + " persons" in texts(at)


def test_calculator_known_value_and_formatting():
    at = calculate(app_on("pages/2_Interpolation_Calculator.py"), 1985, "April 1",
                   "newton_local", 3)
    assert "237,041,704 persons" in texts(at)


def test_calculator_july_first_offset():
    at = calculate(app_on("pages/2_Interpolation_Calculator.py"), 1985, "July 1",
                   "newton_local", 3)
    est = at.session_state["calc_result"]
    assert est.x == 1985.25
    assert est.value == newton_local(YEARS, POP, 1985.25, 3)[0][0]
    labels = [m.label for m in at.metric]
    assert "Difference from official (same date)" in labels


def test_calculator_backward_window_and_extrapolation_warning():
    at = calculate(app_on("pages/2_Interpolation_Calculator.py"), 2025, "July 1",
                   "newton_backward", 7, end=7)
    est = at.session_state["calc_result"]
    assert est.value == float(newton_backward(YEARS, POP, 2025.25, end=7, degree=7))
    assert any("Extrapolation" in w.value for w in at.warning)


def test_calculator_rejects_invalid_window():
    from ui.services import InputError
    with pytest.raises(InputError):
        svc.calculate("newton_forward", 1985, "April 1", degree=7, start=1)


def test_extrapolation_page_shows_warning_and_metrics():
    at = app_on("pages/5_Extrapolation.py")
    assert any("Higher-degree global polynomials" in w.value for w in at.warning)
    at.slider(key="ext_degree").set_value(7).run()
    labels = [m.label for m in at.metric]
    assert "Newton backward projection, degree 7" in labels
    assert "Official Vintage 2025 reference (July 1)" in labels


def test_comparison_page_lists_seven_methods():
    at = app_on("pages/4_Method_Comparison.py")
    df = at.dataframe[0].value
    assert len(df) == 7
    assert "Signed error" in df.columns          # default target is July 1, 1995


@pytest.mark.parametrize("page,minimum", [("pages/3_Difference_Table.py", 1),
                                          ("pages/4_Method_Comparison.py", 1),
                                          ("pages/6_Validation_Results.py", 5),
                                          ("pages/7_Visualizations.py", 4),
                                          ("pages/8_Reports_and_About.py", 10)])
def test_downloads_available(page, minimum):
    at = app_on(page)
    assert len(at.get("download_button")) >= minimum


def test_regeneration_requires_confirmation(monkeypatch):
    import src.run_all as run_all
    calls = []
    monkeypatch.setattr(run_all, "main", lambda: calls.append(1))
    at = app_on("pages/6_Validation_Results.py")
    assert at.button(key="regen_run").disabled
    at.checkbox(key="regen_confirm").check().run()
    at.button(key="regen_run").click().run()
    assert calls == [1]
    assert any("regenerated" in s.value for s in at.success)


@pytest.mark.parametrize("page", ["pages/5_Extrapolation.py", "pages/6_Validation_Results.py",
                                  "pages/7_Visualizations.py", "pages/8_Reports_and_About.py"])
def test_missing_result_files_are_reported_not_crashed(page, tmp_path, monkeypatch):
    monkeypatch.setenv("PIS_RESULTS_DIR", str(tmp_path / "results"))
    monkeypatch.setenv("PIS_REPORT_DIR", str(tmp_path / "report"))
    at = app_on(page)
    assert not at.exception
    assert not at.error
    assert any("not found" in w.value or "not available" in w.value for w in at.warning)
