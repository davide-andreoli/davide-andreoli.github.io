import plotly.graph_objects as go #pyright: ignore[reportMissingTypeStubs]
from typing import Dict, Any

# Typography definitions

FONT            = "IBM Plex Sans, system-ui, sans-serif"
FONT_SIZE_TITLE = 17
FONT_SIZE_AXIS  = 12
FONT_SIZE_TICK  = 11

# Spacing definitions

MARGIN = dict(l=56, r=24, t=56, b=48)

# Categorical palette definitions

COLORS: Dict[str, Any] = {
    "sequence":  ["#2DD4BF", "#6366F1", "#F59E0B", "#F43F5E", "#10B981", "#64748B"],
    "highlight": "#2DD4BF",
    "muted":     "#94A3B8",
    "positive":  "#10B981",
    "negative":  "#F43F5E",
    "neutral":   "#64748B",
}

# Continuous scale definitions (for heatmaps / choropleths)

SCALES: Dict[str, Any] = {
    "sequential": [[0, "#E0F7F4"], [0.5, "#2DD4BF"], [1,   "#1E1B5E"]],
    "diverging":  [[0, "#F43F5E"], [0.5, "#F8FAFC"],  [1,   "#2DD4BF"]],
}

# Mode palette definitions

_LIGHT: Dict[str, str] = {
    "bg": "#F8FAFC",
    "text_primary": "#0F172A",
    "text_muted": "#475569",
    "grid": "#E2E8F0",
    "zero_line": "#CBD5E1",
    "hover_bg": "#FFFFFF",
    "hover_border": "#E2E8F0",
}

_DARK: Dict[str, str] = {
    "bg": "#0F172A",
    "text_primary": "#F1F5F9",
    "text_muted": "#94A3B8",
    "grid": "#1E293B",
    "zero_line": "#334155",
    "hover_bg": "#1E293B",
    "hover_border": "#334155",
}

# Template builder
#   from theme import build_template, COLORS, SCALES
#   fig.update_layout(template=build_template(dark=False))

def build_template(dark: bool = False) -> go.layout.Template:
    p = _DARK if dark else _LIGHT

    axis: Dict[str, Any] = {
        "showgrid": True,
        "gridcolor": p["grid"],
        "griddash": "solid",
        "gridwidth": 0.5,
        "showline": True,
        "linecolor": p["grid"],
        "linewidth": 1,
        "zeroline": True,
        "zerolinecolor": p["zero_line"],
        "zerolinewidth": 1,
        "ticks": "outside",
        "ticklen": 3,
        "tickwidth": 1,
        "tickcolor": p["grid"],
        "tickfont": { "size": FONT_SIZE_TICK, "color": p["text_muted"], "family": FONT },
        "title_font": { "size": FONT_SIZE_AXIS, "color": p["text_muted"], "family": FONT },
    }

    layout: Dict[str, Any] = {
        "paper_bgcolor": "rgba(0,0,0,0)",
        "plot_bgcolor": "rgba(0,0,0,0)",
        "font": { "family": FONT, "size": FONT_SIZE_TICK, "color": p["text_primary"] },
        "title": {
            "font": { "size": FONT_SIZE_TITLE, "color": p["text_primary"], "family": FONT },
            "x": 0.0, "xanchor": "left", "pad": { "l": 0, "b": 8 },
        },
        "margin": MARGIN,
        "xaxis": axis,
        "yaxis": axis,
        "legend": {
            "bgcolor": "rgba(0,0,0,0)",
            "borderwidth": 0,
            "font": { "size": FONT_SIZE_TICK, "color": p["text_muted"], "family": FONT },
            "orientation": "h",
            "yanchor": "bottom", "y": 1.02,
            "xanchor": "left",   "x": 0,
        },
        "hoverlabel": {
            "bgcolor": p["hover_bg"],
            "bordercolor": p["hover_border"],
            "font": { "size": FONT_SIZE_TICK, "color": p["text_primary"], "family": FONT },
        },
        "coloraxis": {
            "colorbar": {
                "outlinewidth": 0,
                "tickfont": { "size": FONT_SIZE_TICK, "color": p["text_muted"], "family": FONT },
                "title_font": { "size": FONT_SIZE_AXIS, "color": p["text_muted"], "family": FONT },
                "len": 0.75, "thickness": 12,
            }
        },
        "colorway": COLORS["sequence"],
    }

    data: Dict[str, Any] = {
        "scatter": [go.Scatter(
            marker = {"size" : 7, "line": {"width": 1, "color": p["bg"]}},
            line   = {"width": 2},
        )],
        "bar": [go.Bar(marker={"line": {"width": 0}, "opacity": 1})],
        "heatmap": [go.Heatmap(colorscale=SCALES["sequential"])],
    }

    return go.layout.Template(layout=layout, data=data)