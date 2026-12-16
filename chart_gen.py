"""
SpotifyQL — Chart Generator
Creates Spotify-themed matplotlib bar charts from MCP query results.
"""

import base64
import io
import json
import os
import tempfile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


# Spotify color palette
BG_COLOR = "#121212"
BAR_COLOR = "#1DB954"
TEXT_COLOR = "#E8E8E8"
GRID_COLOR = "#333333"


def _parse_data(data_str: str) -> tuple[list[str], list[float]]:
    """Extract labels (first string column) and values (first numeric column) from JSON."""
    rows = json.loads(data_str)
    if not rows or not isinstance(rows, list):
        raise ValueError("Expected a non-empty JSON array")

    # Find the first string column and first numeric column
    first_row = rows[0]
    label_key = None
    value_key = None

    for key, val in first_row.items():
        if label_key is None and isinstance(val, str):
            label_key = key
        if value_key is None and isinstance(val, (int, float)):
            value_key = key
        if label_key and value_key:
            break

    if label_key is None or value_key is None:
        raise ValueError("Could not find a string column and a numeric column in the data")

    labels = [str(row.get(label_key, ""))[:40] for row in rows]
    values = [float(row.get(value_key, 0)) for row in rows]
    return labels, values


def _render_chart(data_str: str, title: str = "SpotifyQL Chart") -> plt.Figure:
    """Create a Spotify-themed horizontal bar chart and return the Figure."""
    labels, values = _parse_data(data_str)

    fig, ax = plt.subplots(figsize=(10, max(4, len(labels) * 0.5)))
    fig.patch.set_facecolor(BG_COLOR)
    ax.set_facecolor(BG_COLOR)

    # Horizontal bar chart (reversed so #1 is at the top)
    y_pos = range(len(labels))
    ax.barh(y_pos, values, color=BAR_COLOR, edgecolor=BAR_COLOR, height=0.6)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=10)
    ax.invert_yaxis()

    ax.set_title(title, color=TEXT_COLOR, fontsize=14, fontweight="bold", pad=15)
    ax.tick_params(colors=TEXT_COLOR, labelsize=9)
    ax.xaxis.grid(True, color=GRID_COLOR, linestyle="--", alpha=0.5)
    ax.set_axisbelow(True)

    for spine in ax.spines.values():
        spine.set_visible(False)

    # Value labels on bars
    for i, v in enumerate(values):
        ax.text(v, i, f"  {v:,.2f}" if isinstance(v, float) and v != int(v) else f"  {v:,.0f}",
                va="center", color=TEXT_COLOR, fontsize=9)

    plt.tight_layout()
    return fig


def generate_bar_chart(data_str: str, title: str = "SpotifyQL Chart") -> str:
    """Create a Spotify-themed horizontal bar chart and return the path to the saved PNG."""
    fig = _render_chart(data_str, title)

    tmp = tempfile.NamedTemporaryFile(suffix=".png", delete=False, prefix="spotifyql_")
    fig.savefig(tmp.name, dpi=150, facecolor=BG_COLOR)
    plt.close(fig)

    return tmp.name


def generate_bar_chart_base64(data_str: str, title: str = "SpotifyQL Chart") -> str:
    """Create a Spotify-themed horizontal bar chart and return a base64-encoded PNG string."""
    fig = _render_chart(data_str, title)

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, facecolor=BG_COLOR)
    plt.close(fig)
    buf.seek(0)

    return base64.b64encode(buf.read()).decode("utf-8")
