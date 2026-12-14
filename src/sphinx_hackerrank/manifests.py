"""Load a manifest index for directives that use HackerRank
declarations.
"""

from pathlib import Path

from hackerrank_manifests.guidelines import (
    ResolvedGuideline,
    resolve_guideline,
    validate_guideline_question_ids,
)
from hackerrank_manifests.inspection import inspect_manifests
from hackerrank_manifests.manifests import inside
from sphinx.application import Sphinx
from sphinx.environment import BuildEnvironment
from sphinx.util.typing import ExtensionMetadata
from trycast import checkcast

from sphinx_hackerrank import _manifest_state
from sphinx_hackerrank._config import ConfigRegistrar


def _load_index(
    app: Sphinx, env: BuildEnvironment, _docnames: list[str], /
) -> None:
    """Load the declarations before Sphinx starts reading documents."""
    raw_root_directory: object = app.config["hackerrank_manifest_root"]
    root_directory = checkcast(str, raw_root_directory)
    raw_source_directory: object = app.config[
        "hackerrank_manifest_source_directory"
    ]
    source_directory = checkcast(str, raw_source_directory)
    guide_directory: object = app.config["hackerrank_manifest_guide_directory"]
    root = (Path(app.confdir) / root_directory).resolve()
    guides = None
    if guide_directory is not None:
        guide_directory = checkcast(str, guide_directory)
        guides = inside(root=root, reference=guide_directory)
    index = inspect_manifests(
        root=root,
        source=inside(root=root, reference=source_directory),
        guides=guides,
    )
    if app.config["hackerrank_manifest_validate_guideline_question_ids"]:
        validate_guideline_question_ids(guidelines=index.guidelines)
    data = env.get_domain(domainname=_manifest_state.ManifestDomain.name).data
    data["index"] = index
    data["root"] = root


def read_guideline(*, env: BuildEnvironment, path: Path) -> ResolvedGuideline:
    """Resolve a guideline and track its YAML dependencies.

    Relative paths start at the configured manifest root.
    """
    root = _manifest_state.manifest_root(env=env)
    candidate = root / path
    candidate = candidate.parent.resolve() / candidate.name
    reference = candidate.relative_to(root).as_posix()
    env.note_dependency(filename=candidate)
    if not candidate.is_file():
        raise FileNotFoundError(candidate)
    guideline = _manifest_state.manifest_index(env=env).guidelines.get(
        reference
    )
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

    validate_template_questions_default = False
    registrar.add_config_value(
        "hackerrank_manifest_validate_template_questions",
        validate_template_questions_default,
        "env",
        bool,
    )


def setup(app: Sphinx, /) -> ExtensionMetadata:
    """Register optional manifest support before document reads."""
    _register_config(registrar=app)
    app.add_domain(domain=_manifest_state.ManifestDomain)
    _ = app.connect(
        event="env-before-read-docs", callback=_load_index, priority=400
    )
    return {
        "version": "1",
        "env_version": 2,
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
