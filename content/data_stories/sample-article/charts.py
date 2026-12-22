import plotly.express as px #pyright: ignore[reportMissingTypeStubs]
import plotly.graph_objects as go #pyright: ignore[reportMissingTypeStubs]
import polars as pl

def sample_graph(dataset: pl.DataFrame, template: go.layout.Template):
    fig = px.line(dataset, x="x", y="y")
    fig.update_layout(template = template)
    return fig

CHARTS = {
    "sample_graph": sample_graph,
}