from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from chart_branding import add_project_logo, add_project_legend


def test_logo_and_chart_survive_real_png_rasterization():
    root = Path(__file__).resolve().parents[1]
    output = root / "artifacts" / "chart-branding-raster.png"
    output.parent.mkdir(parents=True, exist_ok=True)

    fig = plt.figure(figsize=(12, 7), dpi=150, facecolor="white")
    ax = fig.add_axes([0.08, 0.12, 0.84, 0.65])
    x = np.arange(30)
    ax.plot(x, 100 + np.sin(x / 3) * 4 + x * 0.25, label="Prezzo")
    ax.plot(x, 100 + x * 0.2, label="Media")
    ax.set_title("SIMULazionario — raster test")
    ax.grid(alpha=0.2)
    add_project_logo(fig, "TEST LAYOUT")
    legend = add_project_legend(fig, ax, ncol=2)
    anchor = legend.get_bbox_to_anchor().transformed(fig.transFigure.inverted())
    assert np.isclose(anchor.x0, 0.585)
    assert np.isclose(anchor.x1, 0.985)
    assert np.isclose(anchor.y0, 0.79)
    assert np.isclose(ax.get_position().y1, 0.77)

    fig.savefig(output, dpi=150, facecolor="white")
    plt.close(fig)

    image = Image.open(output).convert("RGB")
    pixels = np.asarray(image)
    height, width = pixels.shape[:2]
    assert width >= 1600 and height >= 900

    # Inspect the fixed full-width logo viewport, including its far-right wordmark.
    logo_x0, logo_x1 = 0, int(width * 0.34)
    logo_y0, logo_y1 = int(height * 0.005), int(height * 0.284)
    logo = pixels[logo_y0:logo_y1, logo_x0:logo_x1]
    assert logo.size > 0
    right_edge = logo[:, int(logo.shape[1] * 0.90):]
    dark_pixels = np.all(right_edge < 100, axis=2)
    green_pixels = (right_edge[:, :, 1] > right_edge[:, :, 0] * 1.25) & (right_edge[:, :, 1] > 80)
    assert int(dark_pixels.sum() + green_pixels.sum()) >= 8

    # The registered mark sits at the far-right end of the official wordmark.
    # Check its actual raster region so a clipped logo cannot pass on the arrow alone.
    mark_region = pixels[int(height * 0.12):int(height * 0.14),
                         int(width * 0.28):int(width * 0.31)]
    mark_dark = np.all(mark_region < 110, axis=2)
    assert int(mark_dark.sum()) >= 2
    final_letter = pixels[int(height * 0.155):int(height * 0.205),
                          int(width * 0.305):int(width * 0.33)]
    final_letter_dark = np.all(final_letter < 110, axis=2)
    assert int(final_letter_dark.sum()) >= 20

    chart = pixels[int(height * 0.30):int(height * 0.82), int(width * 0.08):int(width * 0.92)]
    assert np.any(np.all(chart < 220, axis=2))
    assert output.stat().st_size > 20_000
