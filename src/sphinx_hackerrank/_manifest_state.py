"""Share resolved manifest state between the Sphinx extensions."""

from collections.abc import Mapping
from collections.abc import Set as AbstractSet
from pathlib import Path
from typing import Never, override

from docutils import nodes
from hackerrank_manifests.inspection import ManifestIndex
from sphinx.addnodes import pending_xref
from sphinx.builders import Builder
from sphinx.domains import Domain
from sphinx.environment import BuildEnvironment
from trycast import checkcast


class ManifestDomain(Domain):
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


def manifest_index(*, env: BuildEnvironment) -> ManifestIndex:
    """Return the manifest index for the current build."""
    value: object = env.get_domain(domainname=ManifestDomain.name).data[
        "index"
    ]
    return checkcast(
        ManifestIndex,
        value,
    )


def manifest_root(*, env: BuildEnvironment) -> Path:
    """Return the resolved manifest root for the current build."""
    value: object = env.get_domain(domainname=ManifestDomain.name).data["root"]
    return checkcast(Path, value)
