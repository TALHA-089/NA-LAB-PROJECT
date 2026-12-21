"""Visualizations: the project's saved scientific figures from results/figures/."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

from ui import services as svc  # noqa: E402
from ui.components import page_header  # noqa: E402

page_header("Visualizations",
            "The four required figures exactly as produced by src/plots.py and saved in "
            "results/figures/.")

FIGURES = [
    ("population_fitted_curve.png", "1. Population and fitted curves",
     "Census counts (April 1, black), the degree-7 Newton polynomial through all eight censuses, "
     "the local cubic Newton curve, and the Census Bureau's July 1 estimates (grey). Red squares "
     "mark the nodes kept in the coarse-grid test."),
    ("error_vs_year.png", "2. Error against year",
     "Signed percentage error of July 1 interpolations against the official estimates. The "
     "shaded 1950–1980 band marks the years when the official series includes Armed Forces "
     "overseas, which the census counts exclude."),
    ("error_vs_degree.png", "3. Error against polynomial degree",
     "Left: coarse-grid test (h = 20). Centre: local Newton against official estimates. Right: "
     "backward extrapolation past 2020 on a log scale, where the error grows sharply with degree."),
    ("error_vs_distance.png", "4. Error against extrapolation distance",
     "Absolute percentage error of projections 1, 3 and 5 years beyond 2020 for every Newton "
     "degree, the two splines and the exponential model (log scale)."),
    ("coarse_grid_error.png", "Supplementary: coarse-grid error",
     "Error of the fixed-window coarse-grid test by degree (written by src.run_coarse_grid)."),
]

for name, title, text in FIGURES:
    path = svc.figure_path(name)
    with st.container(border=True):
        st.subheader(title)
        if not path.is_file():
            st.warning(f"results/figures/{name} was not found. Run “Regenerate All Experiments” "
                       "on the Validation Results page or `python -m src.run_all`.",
                       icon=":material/image_not_supported:")
            continue
        st.image(str(path), width="stretch")
        st.caption(text)
        st.download_button("Download PNG", path.read_bytes(), file_name=name, mime="image/png",
                           icon=":material/download:", key=f"png_{name}")
