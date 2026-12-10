|Build Status| |PyPI|

sphinx-hackerrank
=================

Export Sphinx content as self-contained HTML for HackerRank Interviewer Guidelines.

Quick start
-----------

Install the extension:

.. code-block:: console

   pip install sphinx-hackerrank

Add ``"sphinx_hackerrank"`` to ``extensions`` in ``docs/conf.py``.
Add an export to a document in your toctree:

.. code-block:: rst

   .. hackerrank-export:: interviewer-guidelines/review.html
      :name: Widget review

      Interviewer instructions go here.

Build the guideline:

.. code-block:: console

   sphinx-build -W -b hackerrank docs build/hackerrank

In ``build/hackerrank/interviewer-guidelines/``, open ``index.html`` to preview the exports, read ``index.json`` for the export paths, or use ``review.html`` for upload to HackerRank.

Question and template directives
--------------------------------

These directives read versioned YAML files in the format defined by the separate `hackerrank-manifests project <https://github.com/adamtheturtle/hackerrank-manifests/blob/main/README.rst>`_.
Add ``"sphinx_hackerrank.selection"`` to ``extensions`` to enable them.

.. code-block:: rst

   .. |question| hackerrank-question:: questions/hackerrank-question.yml
   .. |template| hackerrank-template:: questions/hackerrank-interview-template.yml

   Open |template| and select |question|.

   .. hackerrank-questions::

``hackerrank-question`` and ``hackerrank-template`` take paths relative to ``hackerrank_manifest_root``, which defaults to the directory containing ``conf.py``.
Set ``hackerrank_manifest_source_directory = "questions"`` to find the declarations in this example.
``hackerrank-questions`` lists questions from the guideline mapping for the current document.
Set ``hackerrank_manifest_validate_template_questions = True`` to check which questions the template contains.
Sphinx reads the question IDs from the YAML mapping for the guide and checks them against the template passed to ``hackerrank-template``.
The check uses recorded question IDs and excludes local previews.

With ``hackerrank_manifest_guide_directory = "guides"``, ``review.rst`` uses ``guides/review-interviewer-guideline.yml`` relative to the manifest root.

See the `sample project <https://github.com/adamtheturtle/sphinx-hackerrank/tree/main/sample>`_ for collapsible and reusable sections.

See `CONTRIBUTING.rst <https://github.com/adamtheturtle/sphinx-hackerrank/blob/main/CONTRIBUTING.rst>`_ for development.
MIT licensed.

.. |Build Status| image:: https://github.com/adamtheturtle/sphinx-hackerrank/actions/workflows/ci.yml/badge.svg?branch=main
   :target: https://github.com/adamtheturtle/sphinx-hackerrank/actions
.. |PyPI| image:: https://badge.fury.io/py/sphinx-hackerrank.svg
   :target: https://badge.fury.io/py/sphinx-hackerrank
