"""Render question and template names from HackerRank manifests."""

from pathlib import Path
from typing import override

from docutils import nodes
from hackerrank_manifests.manifests import inside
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
        return [nodes.strong(text=name)]


class _GuidelineQuestions(SphinxDirective):
    """Render the declared questions in a document's guideline mapping."""

    @override
    def run(self) -> list[nodes.Node]:
        """List question names in declaration order, excluding
        previews.
        """
        guides: object = self.config["hackerrank_manifest_guide_directory"]
        if not isinstance(guides, str):
            raise self.error(message="Set hackerrank_manifest_guide_directory")
        docname = self.env.docname.removesuffix("-interviewer-guideline")
        path = Path(guides) / f"{docname}-interviewer-guideline.yml"
        try:
            guideline = read_guideline(env=self.env, path=path)
        except (FileNotFoundError, KeyError, ValueError) as error:
            raise self.error(
                message=f"Unknown guideline {path.as_posix()!r}"
            ) from error
        if not bool(guideline.questions):
            raise self.error(
                message=f"No declared questions in {path.as_posix()!r}"
            )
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
