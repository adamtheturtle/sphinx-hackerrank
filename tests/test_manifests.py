"""Load manifest metadata through the optional Sphinx extension."""

from collections.abc import Callable
from pathlib import Path
from textwrap import dedent

import pytest
from sphinx.errors import ExtensionError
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


@pytest.mark.parametrize(argnames="validate_ids", argvalues=[False, True])
def test_manifest_index_checks_duplicate_guideline_ids_when_enabled(
    *,
    make_app: Callable[..., SphinxTestApp],
    tmp_path: Path,
    validate_ids: bool,
) -> None:
    """Allow alternate mappings by default and reject them on request."""
    docs = tmp_path / "docs"
    write_sources(
        source=docs,
        files={
            "index.rst": "Index\n=====\n",
            "first-interviewer-guideline.yml": dedent(
                text="""\
                version: 1
                question_type: code
                questions:
                  - {language: python, name: First, question_id: '13'}
                """
            ),
            "second-interviewer-guideline.yml": dedent(
                text="""\
                version: 1
                question_type: code
                questions:
                  - {language: ruby, name: Second, question_id: '13'}
                """
            ),
        },
    )
    config: dict[str, object] = {
        "extensions": ["sphinx_hackerrank.manifests"],
        "hackerrank_manifest_guide_directory": ".",
    }
    if validate_ids:
        config["hackerrank_manifest_validate_guideline_question_ids"] = True
    app = make_app(srcdir=docs, confoverrides=config)
    if validate_ids:
        with pytest.raises(expected_exception=ExtensionError) as error:
            app.build()
        assert str(object=error.value.orig_exc) == (
            "second-interviewer-guideline.yml: duplicate question 13"
        )
    else:
        app.build()
        assert set(manifest_index(env=app.env).guidelines) == {
            "first-interviewer-guideline.yml",
            "second-interviewer-guideline.yml",
        }
