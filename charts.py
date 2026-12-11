"""
charts.py
Every function builds ONE matplotlib chart and returns the figure.
The app shows the figure and offers it as a PNG download.
"""

import io

import matplotlib
matplotlib.use("Agg")                  # draw charts without opening a window
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

from theme import style_axes, NUCLEOTIDE_COLORS

# One fixed colour per chart type (Miami Sunset colours)
GC_COLOR = "#f4a3bd"
AT_COLOR = "#b79ad8"
LENGTH_COLOR = "#ffc78f"

BASES = ["A", "T", "G", "C"]


def nucleotide_composition_chart(names, percents_list, palette):
    """Grouped bar chart: % of A, T, G, C for each sequence (one fixed colour per base)."""
    figure, axes = plt.subplots(figsize=(9, 4.5))
    bar_width = 0.2
    for base_number, base in enumerate(BASES):
        x_positions = []
        heights = []
        for sequence_number in range(len(names)):
            # shift each base's bar a little to the right so they sit side by side
            x_positions.append(sequence_number + (base_number - 1.5) * bar_width)
            heights.append(percents_list[sequence_number][base])
        axes.bar(x_positions, heights, width=bar_width, color=NUCLEOTIDE_COLORS[base], label=base)
    axes.set_xticks(range(len(names)))
    axes.set_xticklabels(names, rotation=20, ha="right")
    style_axes(figure, axes, palette, "Nucleotide composition", "Sequence", "Percent of bases (%)")
    return figure


def percent_bar_chart(names, values, color, title, y_label, palette):
    """Shared helper: one bar per sequence, a value label on each bar, dashed average line."""
    figure, axes = plt.subplots(figsize=(9, 4.5))
    bars = axes.bar(names, values, color=color, width=0.55, label=y_label)
    axes.bar_label(bars, fmt="%.2f", color=palette["chart_muted"], fontsize=9, padding=3)
    average_value = sum(values) / len(values)
    axes.axhline(average_value, color=palette["chart_muted"], linestyle="--", linewidth=1,
                 label="Average (" + str(round(average_value, 2)) + ")")
    axes.set_ylim(0, 100)
    axes.tick_params(axis="x", rotation=20)
    style_axes(figure, axes, palette, title, "Sequence", y_label)
    return figure


def gc_content_chart(names, gc_values, palette):
    """Bar chart comparing GC% across sequences."""
    return percent_bar_chart(names, gc_values, GC_COLOR,
                             "GC content comparison", "GC content (%)", palette)


def at_content_chart(names, at_values, palette):
    """Bar chart comparing AT% across sequences."""
    return percent_bar_chart(names, at_values, AT_COLOR,
                             "AT content comparison", "AT content (%)", palette)


def length_distribution_chart(names, lengths, palette):
    """Bar chart of sequence lengths with the average length as a dashed line."""
    figure, axes = plt.subplots(figsize=(9, 4.5))
    bars = axes.bar(names, lengths, color=LENGTH_COLOR, width=0.55, label="Length (bp)")
    axes.bar_label(bars, color=palette["chart_muted"], fontsize=9, padding=3)
    average_length = sum(lengths) / len(lengths)
    axes.axhline(average_length, color=palette["chart_muted"], linestyle="--", linewidth=1,
                 label="Average (" + str(round(average_length, 1)) + " bp)")
    axes.tick_params(axis="x", rotation=20)
    style_axes(figure, axes, palette, "Sequence length distribution", "Sequence", "Length (bases)")
    return figure


def identity_heatmap(names, matrix, palette):
    """Heatmap of the pairwise identity table (brighter = more similar)."""
    figure, axes = plt.subplots(figsize=(6.5, 5.5))
    color_map = LinearSegmentedColormap.from_list(
        "miami", [palette["chart_bg"], "#b79ad8", "#f4a3bd", "#ffc78f"])
    image = axes.imshow(matrix, cmap=color_map, vmin=0, vmax=100)
    for row in range(len(names)):
        for column in range(len(names)):
            text_color = palette["chart_text"]
            if matrix[row][column] > 45:
                text_color = "#2a1636"          # dark text on bright cells
            axes.text(column, row, str(matrix[row][column]), ha="center", va="center",
                      color=text_color, fontsize=9, family="monospace")
    axes.set_xticks(range(len(names)))
    axes.set_xticklabels(names, rotation=30, ha="right")
    axes.set_yticks(range(len(names)))
    axes.set_yticklabels(names)
    colorbar = figure.colorbar(image, ax=axes)
    colorbar.ax.tick_params(colors=palette["chart_muted"], length=0)
    colorbar.outline.set_visible(False)
    style_axes(figure, axes, palette, "Pairwise identity (%)", "", "")
    axes.grid(False)                               # no grid lines on a heatmap
    return figure


def figure_to_png(figure):
    """Turn a matplotlib figure into PNG bytes (for the download buttons)."""
    buffer = io.BytesIO()
    figure.savefig(buffer, format="png", dpi=150, facecolor=figure.get_facecolor())
    return buffer.getvalue()
