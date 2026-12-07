"""Load manifest metadata through the optional Sphinx extension."""

from collections.abc import Callable
from pathlib import Path

import pytest
from sphinx.testing.util import SphinxTestApp

from sphinx_hackerrank.manifests import manifest_index
from tests.builds import write_sources


@pytest.mark.parametrize(argnames="include_guides", argvalues=[False, True])
def test_manifest_index(
    *,
    make_app: Callable[..., SphinxTestApp],
    tmp_path: Path,
    include_guides: bool,
) -> None:
    """Resolve paths from the configuration and expose typed metadata."""
    docs = tmp_path / "docs"
    write_sources(
        source=docs,
        files={
            "index.rst": (
                "Index\n=====\n\nSee :any:`details`.\n\n"
                ".. _details:\n\nDetails\n-------\n"
            )
        },
    )
    questions = tmp_path / "questions"
    questions.mkdir()
    _ = (questions / "hackerrank-question.yml").write_text(
        data="version: 1\nquestion_type: whiteboard\nname: Draw a map\n"
        "problem_statement: Draw a route.\nrecommended_duration: 30\n",
        encoding="utf-8",
    )
    _ = (docs / "maps-interviewer-guideline.yml").write_text(
        data="version: 1\nquestion_type: whiteboard\nquestions:\n"
        "  - {language: general, name: Draw a route}\n",
        encoding="utf-8",
    )
    app = make_app(
        srcdir=docs,
        exception_on_warning=True,
        confoverrides={
            "extensions": ["sphinx_hackerrank.manifests"],
            "hackerrank_manifest_root": "..",
            "hackerrank_manifest_source_directory": "questions",
            "hackerrank_manifest_guide_directory": "docs"
            if include_guides
            else None,
        },
    )
    app.build()

    html = (Path(app.outdir) / "index.html").read_text(encoding="utf-8")
    assert 'href="#details"' in html

    index = manifest_index(env=app.env)
    assert (
        index.questions["questions/hackerrank-question.yml"].name
        == "Draw a map"
    )
    assert list(index.guidelines) == (
        ["docs/maps-interviewer-guideline.yml"] if include_guides else []
    )
