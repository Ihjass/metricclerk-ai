"""Build a local chart from validated aggregate rows, never from code or raw data."""
from pathlib import Path
import html


def chart_data(result):
    if result["chart"] not in ("bar", "line") or result["group_by"] is None:
        return None
    return {
        "x": [r["group"] if isinstance(r["group"], (int, float)) else
              html.escape(str(r["group"]), quote=True) for r in result["rows"]],
        "y": [r["value"] for r in result["rows"]],
        "x_label": result["group_by"],
        "y_label": result["metric"] + (" " + result["column"] if result["column"] else ""),
    }


def write_chart(result, output: Path):
    from plotly import graph_objects as go
    data = chart_data(result)
    if data is None or not data["x"]:
        return None
    if output.suffix.lower() != ".html":
        raise ValueError("Chart output must be HTML.")
    if result["chart"] == "bar":
        trace = go.Bar(x=data["x"], y=data["y"])
    else:
        trace = go.Scatter(x=data["x"], y=data["y"], mode="lines+markers")
    fig = go.Figure(trace)
    fig.update_layout(title=f'{data["y_label"]} by {data["x_label"]}',
                      xaxis_title=data["x_label"], yaxis_title=data["y_label"],
                      template="plotly_white")
    fig.update_xaxes(type="linear" if all(isinstance(x, (int, float)) for x in data["x"]) else "category")
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.write_html(str(output), include_plotlyjs=True, auto_open=False)
    return output
