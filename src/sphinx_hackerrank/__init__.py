"""Sphinx extension for portable HackerRank Interviewer Guidelines."""

from importlib.metadata import version
from pathlib import Path

from sphinx.application import Sphinx
from sphinx.config import Config
from sphinx.util.typing import ExtensionMetadata
from trycast import checkcast

from sphinx_hackerrank._config import ConfigRegistrar
from sphinx_hackerrank.builder import HackerRankBuilder
from sphinx_hackerrank.exports import (
    GuidelineExportDirective,
    GuidelineExportNode,
    HackerRankDomain,
    native_export_containers,
)
from sphinx_hackerrank.writer import depart_export, visit_export

__all__ = ["GuidelineExportNode"]

__version__: str = version(distribution_name="sphinx-hackerrank")


def _add_static_path(_app: Sphinx, config: Config, /) -> None:
    """Make the guideline assets available to themed HTML pages."""
    raw_static_paths: object = config["html_static_path"]
    static_paths = checkcast(
        list[object] | tuple[object, ...], raw_static_paths
    )
    config["html_static_path"] = [
        *static_paths,
        str(object=Path(__file__).parent / "static"),
    ]


def _register_config(*, registrar: ConfigRegistrar) -> None:
    """Register settings for rendering."""
    registrar.add_config_value(
        "hackerrank_source_url", None, "html", (str, type(None))
    )
    registrar.add_config_value(
        "hackerrank_source_suffix", ".html", "html", str
    )
    source_anchors_default = True
    registrar.add_config_value(
        "hackerrank_source_anchors", source_anchors_default, "html", bool
    )


def setup(app: Sphinx, /) -> ExtensionMetadata:
    """Register portable HTML export and its scoped styles."""
    _ = app.connect(event="config-inited", callback=_add_static_path)
    app.add_css_file(filename="interviewer_guideline.css")
    app.add_node(node=GuidelineExportNode, html=(visit_export, depart_export))
    app.add_directive(name="hackerrank-export", cls=GuidelineExportDirective)
    app.add_domain(domain=HackerRankDomain)
    _ = app.connect(
        event="doctree-resolved", callback=native_export_containers, priority=0
    )
    app.add_builder(builder=HackerRankBuilder)
    _register_config(registrar=app)
    return {
        "version": __version__,
        "env_version": 3,
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
