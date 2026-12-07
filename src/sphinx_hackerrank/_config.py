"""Shared types for Sphinx configuration registration."""

from typing import Literal, Protocol, runtime_checkable


@runtime_checkable
class ConfigRegistrar(Protocol):
    """The configuration registration interface used by this extension."""

    def add_config_value(
        self,
        _name: str,
        _default: object,
        _rebuild: Literal["html", "env"],
        _types: type[object] | tuple[type[object], ...],
        /,
    ) -> None:
        """Register a Sphinx configuration option."""
        ...
