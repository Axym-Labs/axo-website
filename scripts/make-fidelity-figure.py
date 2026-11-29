#!/usr/bin/env python3
"""Write the fidelity figure of the overview page as inline SVG between its markers.

The SVG takes its colours from CSS variables (--fig-*, --muted, --text), so one figure follows the
light and the dark theme and its text is set in the page font. Values: AxoBench v2 test split,
mean over the 12 training cells (the table on the model page).

    python scripts/make-fidelity-figure.py
"""
from __future__ import annotations

from pathlib import Path

PAGE = Path(__file__).resolve().parent.parent / "src/content/docs/overview.md"
START, END = "<!-- fidelity-figure:start -->", "<!-- fidelity-figure:end -->"

MODELS = [("tcn", "TCN"), ("elm", "Branch-ELM"), ("small", "AxoSim small"), ("medium", "AxoSim medium")]
PANELS = [
    ("Mean F1 ↑", {"tcn": 0.314, "elm": 0.313, "small": 0.476, "medium": 0.589}, 0.6, [0, 0.2, 0.4, 0.6], "{:.1f}"),
    ("Event error (mV) ↓", {"tcn": 13.2, "elm": 13.3, "small": 11.87, "medium": 10.68}, 15, [0, 5, 10, 15], "{:.0f}"),
    ("Subthreshold error (mV) ↓", {"tcn": 1.20, "elm": 1.12, "small": 1.075, "medium": 0.908}, 1.5, [0, 0.5, 1.0, 1.5], "{:.1f}"),
]
FORMAT = {"Mean F1 ↑": "{:.3f}", "Event error (mV) ↓": "{:.2f} mV", "Subthreshold error (mV) ↓": "{:.3f} mV"}

WIDTH, HEIGHT = 760, 250
LEGEND_Y = 14
TOP, BOTTOM = 66, 226          # plot area
LEFT_PAD, GAP = 34, 30          # room for tick labels, space between panels
BAR, BAR_GAP = 30, 2


def bar_path(x: float, y: float, width: float, height: float, radius: float = 4) -> str:
    """A bar anchored at the baseline with rounded top corners."""
    r = min(radius, height, width / 2)
    return (f"M{x:.1f},{y + height:.1f}V{y + r:.1f}Q{x:.1f},{y:.1f} {x + r:.1f},{y:.1f}"
            f"H{x + width - r:.1f}Q{x + width:.1f},{y:.1f} {x + width:.1f},{y + r:.1f}V{y + height:.1f}Z")


def figure() -> str:
    panel_width = (WIDTH - 2 * GAP) / 3
    out = [f'<figure class="fidelity-figure"><svg viewBox="0 0 {WIDTH} {HEIGHT}" role="img" '
           'aria-labelledby="fidelity-title fidelity-desc">',
           '<title id="fidelity-title">Fidelity of AxoSim and the AxoBench baselines</title>',
           '<desc id="fidelity-desc">Three bar panels: Mean F1, event error and subthreshold error for TCN, Branch-ELM, '
           'AxoSim small and AxoSim medium on the AxoBench v2 test split. AxoSim medium has the highest Mean F1 and the '
           'lowest errors, followed by AxoSim small.</desc>']
    # legend row above the panels
    x = 0.0
    for key, label in MODELS:
        out.append(f'<rect class="fig-{key}" x="{x:.1f}" y="{LEGEND_Y - 9}" width="11" height="11" rx="2"/>'
                   f'<text class="fig-legend" x="{x + 17:.1f}" y="{LEGEND_Y}">{label}</text>')
        x += 17 + 7.4 * len(label) + 26
    for index, (title, values, top, ticks, tick_format) in enumerate(PANELS):
        left = index * (panel_width + GAP)
        plot_left, plot_right = left + LEFT_PAD, left + panel_width
        out.append(f'<text class="fig-title" x="{plot_left:.1f}" y="{TOP - 16}">{title}</text>')
        for tick in ticks:
            y = BOTTOM - (BOTTOM - TOP) * tick / top
            out.append(f'<line class="fig-grid" x1="{plot_left:.1f}" x2="{plot_right:.1f}" y1="{y:.1f}" y2="{y:.1f}"/>')
            out.append(f'<text class="fig-tick" x="{plot_left - 7:.1f}" y="{y + 4:.1f}" text-anchor="end">{tick_format.format(tick)}</text>')
        group = len(MODELS) * BAR + (len(MODELS) - 1) * BAR_GAP
        x = plot_left + (plot_right - plot_left - group) / 2
        for key, label in MODELS:
            value = values[key]
            height = (BOTTOM - TOP) * value / top
            out.append(f'<path class="fig-{key}" d="{bar_path(x, BOTTOM - height, BAR, height)}">'
                       f'<title>{label}: {FORMAT[title].format(value)}</title></path>')
            x += BAR + BAR_GAP
        out.append(f'<line class="fig-axis" x1="{plot_left:.1f}" x2="{plot_right:.1f}" y1="{BOTTOM}" y2="{BOTTOM}"/>')
    out.append("</svg></figure>")
    return "\n".join(out)


def main() -> None:
    text = PAGE.read_text()
    head, rest = text.split(START, 1)
    _, tail = rest.split(END, 1)
    PAGE.write_text(head + START + "\n" + figure() + "\n" + END + tail)
    print(f"wrote the fidelity figure into {PAGE.name}")


if __name__ == "__main__":
    main()
