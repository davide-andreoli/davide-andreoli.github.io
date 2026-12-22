from pathlib import Path
import yaml
import importlib.util
from types import ModuleType
import plotly.graph_objects as go #pyright: ignore[reportMissingTypeStubs]
import sys


ROOT = Path(__file__).resolve().parents[2]
STATIC_DIR = ROOT / "static" / "generated"
VIZ_DIR = ROOT / "viz"
DATA_STORIES_DIR = ROOT / "content" / "data_stories"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from viz.shared.theme import build_template


def load_module(module_name: str, file_path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    if not spec or not spec.loader:
        raise ValueError(f"Invalid module {module_name} in {file_path}.")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    return module


def load_article_config(article_dir: Path) -> dict[str, str]:
    with open(article_dir / "article.yaml") as f:
        return yaml.safe_load(f)


def generate_article(article_dir: Path, template: go.layout.Template):
    config = load_article_config(article_dir)
    slug = config["slug"]

    dataset_module = load_module(f"{slug}.dataset", article_dir / "dataset.py")
    charts_module = load_module(f"{slug}.charts", article_dir / "charts.py")

    df = dataset_module.build_dataset()

    output_dir = article_dir / "html"
    output_dir.mkdir(parents=True, exist_ok=True)

    for chart_name in config["charts"]:
        chart_fn = charts_module.CHARTS[chart_name]
        fig = chart_fn(df, template)

        fig.write_html(output_dir / f"{chart_name}.html", include_plotlyjs="cdn", full_html=False)

        print(f"Generated {slug}/{chart_name}")


def main():

    template = build_template()

    for article_dir in DATA_STORIES_DIR.iterdir():
        if not article_dir.is_dir():
            continue

        print(article_dir)
        generate_article(article_dir, template)


if __name__ == "__main__":
    main()