from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from chart_branding import add_project_logo, add_project_legend


def test_shared_header_preserves_complete_logo_and_compact_legend():
    fig, ax = plt.subplots(figsize=(12, 7), facecolor="white")
    ax.plot([1, 2, 3], [2, 3, 4], label="Prezzo €4.000")
    ax.axhline(3, label="Supporto €3.000")
    logo_ax = add_project_logo(fig, "NVDA | ANALISI MULTI-TIMEFRAME")
    legend = add_project_legend(fig, ax, ncol=2, fontsize=7)
    fig.canvas.draw()

    original = logo_ax.get_position(original=True)
    assert np.isclose(original.x0, 0.0)
    logo_height, logo_width = logo_ax.images[0].get_array().shape[:2]
    expected_width = 0.39
    expected_height = expected_width * fig.get_figwidth() / ((logo_width / logo_height) * fig.get_figheight())
    assert np.isclose(original.width, expected_width)
    assert np.isclose(original.height, expected_height)
    assert np.isclose(original.y0, min(0.875 - expected_height / 2, 0.995 - expected_height))
    assert len(fig.texts) == 1
    assert fig.texts[0].get_position() == (0.46, 0.875)
    assert "\n" in fig.texts[0].get_text()
    assert logo_ax.get_aspect() == "auto"
    active = logo_ax.get_position()
    assert np.isclose(active.width, expected_width)
    assert np.isclose(active.height, expected_height)
    assert active.y1 <= 0.995 + 1e-9
    assert active.x1 < fig.texts[0].get_position()[0]
    legend_anchor = legend.get_bbox_to_anchor().transformed(fig.transFigure.inverted())
    assert np.isclose(legend_anchor.x0, 0.585)
    assert np.isclose(legend_anchor.x1, 0.985)
    assert np.isclose(legend_anchor.width, 0.40)
    assert ax.get_legend() is None

    plt.close(fig)


def test_all_png_renderers_use_shared_branding_and_reclaimed_plot_area():
    root = Path(__file__).resolve().parents[1]
    expected = {
        "technical_analysis.py": "top=.77",
        "indicator_scanners.py": "top=.77",
        "projections.py": "subplots_adjust(bottom=.082,top=.77)",
        "fractal_scanner.py": "subplots_adjust(bottom=.082,top=.77)",
        "top_scanner.py": "subplots_adjust(bottom=.082,top=.77)",
        "candlestick_scanner.py": "[.09, .19, .84, .578]",
        "gap_scanner.py": "[.075, .245, .87, .538]",
    }
    for name, layout in expected.items():
        source = (root / name).read_text(encoding="utf-8")
        assert "add_project_logo" in source, name
        assert "add_project_logo(fig" in source, name
        assert layout in source, name
        if name == "top_scanner.py":
            assert "fig.legend(" in source and "mode=" in source and "expand" in source, name
            assert "bbox_to_anchor=(.585,.79,.40,.17)" in source, name
        else:
            assert "add_project_legend(fig" in source, name
        if name == "candlestick_scanner.py":
            assert "fig.text(.46, .89" in source, "candlestick header must clear enlarged logo"
            assert "fig.text(.41, .845" not in source, "candlestick subtitle must align with central header"
            assert 'fig.text(.625, .89' not in source, "candlestick score must not overlap widened legend"
            assert "EVIDENZA {item['evidence_score']}/100" in source, "evidence moved to footer outside legend"
        if name == "projections.py":
            assert source.count("add_project_logo(fig") == 2
            assert source.count("add_project_legend(fig") == 2
