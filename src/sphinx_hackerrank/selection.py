"""Render question and template names from HackerRank manifests."""

from pathlib import Path
from typing import override

from docutils import nodes
from hackerrank_manifests.guidelines import ResolvedGuideline
from hackerrank_manifests.manifests import (
    GuidelineReference,
    ProjectReference,
    inside,
)
from sphinx.application import Sphinx
from sphinx.util.docutils import SphinxDirective
from sphinx.util.typing import ExtensionMetadata

from sphinx_hackerrank._manifest_state import manifest_index, manifest_root
from sphinx_hackerrank.manifests import read_guideline


class _ManifestName(SphinxDirective):
    """Render a question or template name as strong text."""

    required_arguments = 1

    @override
    def run(self) -> list[nodes.Node]:
        """Resolve the manifest path relative to the configured root."""
        root = manifest_root(env=self.env)
        index = manifest_index(env=self.env)
        manifests = (
            index.questions
            if self.name == "hackerrank-question"
            else index.templates
        )
        try:
            path = inside(root=root, reference=self.arguments[0])
            name = manifests[path.relative_to(root).as_posix()].name
        except (KeyError, ValueError) as error:
            raise self.error(
                message=f"{self.name}: unknown manifest {self.arguments[0]!r}"
            ) from error
        self.env.note_dependency(filename=path)
        if (
            self.name == "hackerrank-template"
            and self.config["hackerrank_manifest_validate_template_questions"]
        ):
            self._check_template_questions(
                reference=path.relative_to(root).as_posix()
            )
        return [nodes.strong(text=name)]

    def _check_template_questions(self, *, reference: str) -> None:
        """Check that the template includes the questions in the guide."""
        guide = _current_guideline(self)
        index = manifest_index(env=self.env)
        root = manifest_root(env=self.env)
        template = index.templates[reference]
        ids: set[str | None] = set()
        for entry in template.questions:
            if isinstance(entry, GuidelineReference):
                mapping = read_guideline(
                    env=self.env, path=Path(entry.guideline)
                )
                variants = {
                    view.language: view
                    for view in [*mapping.questions, *mapping.previews]
                }
                ids.update(
                    view.question_id
                    for view in entry.select(variants=variants)
                )
            elif isinstance(entry, ProjectReference):
                self.env.note_dependency(filename=root / entry.project)
                ids.add(index.questions[entry.project].question_id)
            else:
                ids.add(entry.question_id)
        missing = [
            question.name
            for question in guide.questions
            if question.question_id is None or question.question_id not in ids
        ]
        if bool(missing):
            raise self.error(
                message=(
                    f"{reference} omits declared question IDs: "
                    + ", ".join(missing)
                )
            )


def _current_guideline(directive: SphinxDirective, /) -> ResolvedGuideline:
    """Read the mapping for the current document."""
    guides: object = directive.config["hackerrank_manifest_guide_directory"]
    if not isinstance(guides, str):
        raise directive.error(
            message="Set hackerrank_manifest_guide_directory"
        )
    docname = directive.env.docname.removesuffix("-interviewer-guideline")
    path = Path(guides) / f"{docname}-interviewer-guideline.yml"
    try:
        guideline = read_guideline(env=directive.env, path=path)
    except (FileNotFoundError, KeyError, ValueError) as error:
        raise directive.error(
            message=f"Unknown guideline {path.as_posix()!r}"
        ) from error
    if not bool(guideline.questions):
        raise directive.error(
            message=f"No declared questions in {path.as_posix()!r}"
        )
    return guideline


class _GuidelineQuestions(SphinxDirective):
    """Render the declared questions in a document's guideline mapping."""

    @override
    def run(self) -> list[nodes.Node]:
        """List question names in declaration order, excluding
        previews.
        """
        guideline = _current_guideline(self)
        listing = nodes.bullet_list()
        for question in guideline.questions:
            paragraph = nodes.paragraph()
            paragraph += nodes.strong(text=question.name)
            item = nodes.list_item()
            item += paragraph
            listing += item
        return [listing]


def setup(app: Sphinx, /) -> ExtensionMetadata:
    """Register optional directives that display manifest question
    names.
    """
    app.setup_extension(extname="sphinx_hackerrank.manifests")
    app.add_directive(name="hackerrank-question", cls=_ManifestName)
    app.add_directive(name="hackerrank-template", cls=_ManifestName)
    app.add_directive(name="hackerrank-questions", cls=_GuidelineQuestions)
    return {
        "version": "1",
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
