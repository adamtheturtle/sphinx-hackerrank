"""A consumer authors ordinary RST and declares structured exports."""

# Sphinx requires lowercase names for its configuration settings.
# pylint: disable=invalid-name

extensions = [
    "sphinx.ext.coverage",
    "sphinx_hackerrank",
    "sphinx_section_include",
    "sphinx_toolbox.collapse",
]
project = "Widget exercise"

coverage_modules = ["sphinx_hackerrank"]
