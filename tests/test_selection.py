"""Render selection instructions for a standalone documentation
project.
"""

from collections.abc import Callable
from pathlib import Path

import pytest
from sphinx.errors import SphinxWarning
from sphinx.testing.util import SphinxTestApp

from tests.builds import write_sources


def _selection_project(*, root: Path, docname: str) -> dict[str, object]:
    """Place docs and manifests in separately configured directories."""
    guide = docname.removesuffix("-interviewer-guideline")
    write_sources(
        source=root / "docs" / "source",
        files={
            f"{docname}.rst": (
                "Guide\n=====\n\n"
                ".. |template| hackerrank-template:: "
                "questions/hackerrank-interview-template.yml\n"
                ".. |question| hackerrank-question:: "
                "questions/hackerrank-question.yml\n\n"
                "Open |template| and select |question|.\n\n"
                ".. hackerrank-questions::\n"
            )
        },
    )
    files = {
        "questions/hackerrank-interview-template.yml": (
            "version: 1\nname: Coding interview\n"
            "questions: [{question_id: '13'}]\n"
        ),
        "questions/hackerrank-question.yml": (
            "version: 1\nquestion_type: whiteboard\nname: Draw a map\n"
            "problem_statement: Draw a route.\nrecommended_duration: 30\n"
        ),
        "starter/hackerrank-question.yml": (
            "version: 1\nquestion_type: whiteboard\nname: Trace a route\n"
            "problem_statement: Trace a route.\nrecommended_duration: 30\n"
        ),
        f"guides/{guide}-interviewer-guideline.yml": (
            "version: 1\nquestion_type: whiteboard\nquestions:\n"
            "  - {language: first, name: Read a map}\n"
            "  - language: second\n"
            "    project: starter/hackerrank-question.yml\n"
            "previews:\n  - {language: preview, name: Unpublished question}\n"
        ),
    }
    for reference, text in files.items():
        path = root / "content" / reference
        path.parent.mkdir(parents=True, exist_ok=True)
        _ = path.write_text(data=text, encoding="utf-8")
    return {
        "extensions": ["sphinx_hackerrank.selection"],
        "root_doc": docname,
        "hackerrank_manifest_root": "../../content",
        "hackerrank_manifest_source_directory": "questions",
        "hackerrank_manifest_guide_directory": "guides",
    }


@pytest.mark.parametrize(
    argnames="docname", argvalues=["index", "topics/map-interviewer-guideline"]
)
def test_selection_tracks_manifest_names(
    *, make_app: Callable[..., SphinxTestApp], tmp_path: Path, docname: str
) -> None:
    """Each declaration independently invalidates the page using its
    name.
    """
    app = make_app(
        srcdir=tmp_path / "docs" / "source",
        buildername="html",
        exception_on_warning=True,
        confoverrides=_selection_project(root=tmp_path, docname=docname),
    )
    app.build()
    output = Path(app.outdir) / f"{docname}.html"
    html = output.read_text(encoding="utf-8")
    assert (
        "Open <strong>Coding interview</strong> and select "
        "<strong>Draw a map</strong>." in html
    )
    assert html.index("<strong>Read a map</strong>") < html.index(
        "<strong>Trace a route</strong>"
    )
    assert "Unpublished question" not in html

    guide = docname.removesuffix("-interviewer-guideline")
    names = {
        "questions/hackerrank-interview-template.yml": "Coding interview",
        "questions/hackerrank-question.yml": "Draw a map",
        f"guides/{guide}-interviewer-guideline.yml": "Read a map",
        "starter/hackerrank-question.yml": "Trace a route",
    }
    for reference, old in names.items():
        path = tmp_path / "content" / reference
        new = f"Updated {old}"
        _ = path.write_text(
            data=path.read_text(encoding="utf-8").replace(old, new),
            encoding="utf-8",
        )
        app.build()
        html = output.read_text(encoding="utf-8")
        assert f"<strong>{new}</strong>" in html
        assert f"<strong>{old}</strong>" not in html


@pytest.mark.parametrize(
    argnames=("reference", "match"),
    argvalues=[
        ("guides/index-interviewer-guideline.yml", "Unknown guideline"),
        ("questions/hackerrank-interview-template.yml", "unknown manifest"),
        ("questions/hackerrank-question.yml", "unknown manifest"),
    ],
)
def test_selection_reports_missing_declaration(
    *,
    make_app: Callable[..., SphinxTestApp],
    tmp_path: Path,
    reference: str,
    match: str,
) -> None:
    """A missing declaration identifies the unresolved reference."""
    config = _selection_project(root=tmp_path, docname="index")
    (tmp_path / "content" / reference).unlink()
    app = make_app(
        srcdir=tmp_path / "docs" / "source",
        buildername="html",
        exception_on_warning=True,
        confoverrides=config,
    )
    with pytest.raises(expected_exception=SphinxWarning, match=match):
        app.build()


@pytest.mark.parametrize(argnames="configured", argvalues=[True, False])
def test_selection_requires_mapped_questions(
    *, make_app: Callable[..., SphinxTestApp], tmp_path: Path, configured: bool
) -> None:
    """A question list requires a guide directory and a non-preview
    entry.
    """
    config = _selection_project(root=tmp_path, docname="index")
    if configured:
        mapping = (
            tmp_path / "content" / "guides" / "index-interviewer-guideline.yml"
        )
        _ = mapping.write_text(
            data="version: 1\nquestion_type: whiteboard\n"
            "previews: [{language: preview, name: Preview question}]\n",
            encoding="utf-8",
        )
        match = "No declared questions"
    else:
        config["hackerrank_manifest_guide_directory"] = None
        match = "Set hackerrank_manifest_guide_directory"
    app = make_app(
        srcdir=tmp_path / "docs" / "source",
        buildername="html",
        exception_on_warning=True,
        confoverrides=config,
    )
    with pytest.raises(expected_exception=SphinxWarning, match=match):
        app.build()


def test_template_checks_recorded_questions_on_rebuild(
    *, make_app: Callable[..., SphinxTestApp], tmp_path: Path
) -> None:
    """Changing the ID of a template member invalidates the guide."""
    config = _selection_project(root=tmp_path, docname="index")
    config["hackerrank_manifest_validate_template_questions"] = True
    root = tmp_path / "content"
    template = root / "questions/hackerrank-interview-template.yml"
    _ = template.write_text(
        data="version: 1\nname: Coding interview\nquestions:\n"
        "  - guideline: guides/index-interviewer-guideline.yml\n"
        "    languages: [first]\n"
        "  - question_id: '99'\n"
        "  - project: template-member/hackerrank-question.yml\n",
        encoding="utf-8",
    )
    mapping = root / "guides/index-interviewer-guideline.yml"
    _ = mapping.write_text(
        data=mapping.read_text(encoding="utf-8").replace(
            "name: Read a map}", "name: Read a map, question_id: '13'}"
        ),
        encoding="utf-8",
    )
    project = root / "starter/hackerrank-question.yml"
    project_data = project.read_text(encoding="utf-8") + "question_id: '14'\n"
    _ = project.write_text(data=project_data, encoding="utf-8")
    template_member = root / "template-member/hackerrank-question.yml"
    template_member.parent.mkdir()
    _ = template_member.write_text(data=project_data, encoding="utf-8")
    app = make_app(
        srcdir=tmp_path / "docs" / "source",
        buildername="html",
        exception_on_warning=True,
        confoverrides=config,
    )
    app.build()
    _ = template_member.write_text(
        data=project_data.replace("'14'", "'15'"), encoding="utf-8"
    )
    with pytest.raises(
        expected_exception=SphinxWarning,
        match=r"omits declared question IDs: Trace a route",
    ):
        app.build()
