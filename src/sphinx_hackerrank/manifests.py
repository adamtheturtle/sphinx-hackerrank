"""Load a manifest index for directives that use HackerRank
declarations.
"""

from collections.abc import Mapping
from collections.abc import Set as AbstractSet
from pathlib import Path
from typing import Never, override

from docutils import nodes
from hackerrank_manifests.guidelines import (
    ResolvedGuideline,
    resolve_guideline,
    validate_guideline_question_ids,
)
from hackerrank_manifests.inspection import ManifestIndex, inspect_manifests
from hackerrank_manifests.manifests import inside
from sphinx.addnodes import pending_xref
from sphinx.application import Sphinx
from sphinx.builders import Builder
from sphinx.domains import Domain
from sphinx.environment import BuildEnvironment
from sphinx.util.typing import ExtensionMetadata

from sphinx_hackerrank._config import ConfigRegistrar


class _ManifestDomain(Domain):
    """Store the manifest index for an entire Sphinx build."""

    name = "hackerrank-manifests"
    label = "HackerRank manifests"

    @override
    def merge_domaindata(
        self, docnames: AbstractSet[str], otherdata: Mapping[str, object]
    ) -> None:
        """Keep the index loaded by the main process."""

    @override
    def resolve_any_xref(
        self,
        env: BuildEnvironment,
        fromdocname: str,
        builder: Builder,
        target: str,
        node: pending_xref,
        contnode: nodes.Element,
    ) -> Never:
        """Leave cross-references to Sphinx's standard domains."""
        raise NotImplementedError


def _load_index(
    app: Sphinx, env: BuildEnvironment, _docnames: list[str], /
) -> None:
    """Load the declarations before Sphinx starts reading documents."""
    root_directory: object = app.config["hackerrank_manifest_root"]
    source_directory: object = app.config[
        "hackerrank_manifest_source_directory"
    ]
    guide_directory: object = app.config["hackerrank_manifest_guide_directory"]
    assert isinstance(root_directory, str)
    assert isinstance(source_directory, str)
    root = (Path(app.confdir) / root_directory).resolve()
    guides = None
    if guide_directory is not None:
        assert isinstance(guide_directory, str)
        guides = inside(root=root, reference=guide_directory)
    index = inspect_manifests(
        root=root,
        source=inside(root=root, reference=source_directory),
        guides=guides,
    )
    if app.config["hackerrank_manifest_validate_guideline_question_ids"]:
        validate_guideline_question_ids(guidelines=index.guidelines)
    data = env.get_domain(domainname=_ManifestDomain.name).data
    data["index"] = index
    data["root"] = root


def _manifest_index(*, env: BuildEnvironment) -> ManifestIndex:
    """Return the manifest index for the current build."""
    index: object = env.get_domain(domainname=_ManifestDomain.name).data[
        "index"
    ]
    assert isinstance(index, ManifestIndex)
    return index


def _manifest_root(*, env: BuildEnvironment) -> Path:
    """Return the resolved manifest root for the current build."""
    root: object = env.get_domain(domainname=_ManifestDomain.name).data["root"]
    assert isinstance(root, Path)
    return root


def read_guideline(*, env: BuildEnvironment, path: Path) -> ResolvedGuideline:
    """Resolve a guideline and track its YAML dependencies.

    Relative paths start at the configured manifest root.
    """
    root = _manifest_root(env=env)
    candidate = root / path
    candidate = candidate.parent.resolve() / candidate.name
    reference = candidate.relative_to(root).as_posix()
    env.note_dependency(filename=candidate)
    if not candidate.is_file():
        raise FileNotFoundError(candidate)
    guideline = _manifest_index(env=env).guidelines.get(reference)
    if guideline is None:
        guideline = resolve_guideline(
            root=root, path=inside(root=root, reference=reference)
        )
    for view in guideline.questions:
        if view.project is not None:
            env.note_dependency(filename=root / view.project)
    return guideline


def _register_config(*, registrar: ConfigRegistrar) -> None:
    """Register the manifest paths and validation settings."""
    registrar.add_config_value("hackerrank_manifest_root", ".", "env", str)
    registrar.add_config_value(
        "hackerrank_manifest_source_directory", ".", "env", str
    )
    registrar.add_config_value(
        "hackerrank_manifest_guide_directory", None, "env", (str, type(None))
    )
    validate_guideline_ids_default = False
    registrar.add_config_value(
        "hackerrank_manifest_validate_guideline_question_ids",
        validate_guideline_ids_default,
        "env",
        bool,
    )


def setup(app: Sphinx, /) -> ExtensionMetadata:
    """Register optional manifest support before document reads."""
    _register_config(registrar=app)
    app.add_domain(domain=_ManifestDomain)
    _ = app.connect(
        event="env-before-read-docs", callback=_load_index, priority=400
    )
    return {
        "version": "1",
        "env_version": 2,
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
