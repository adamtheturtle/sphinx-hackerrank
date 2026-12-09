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

In ``build/hackerrank/interviewer-guidelines/``, open ``index.html`` to preview the exports,
read ``index.json`` for the export paths, or use ``review.html`` for upload to HackerRank.

See the `sample project <https://github.com/adamtheturtle/sphinx-hackerrank/tree/main/sample>`_ for collapsible and reusable sections.
Enable ``sphinx_hackerrank.selection`` to display question and template names from HackerRank manifests.

See `CONTRIBUTING.rst <https://github.com/adamtheturtle/sphinx-hackerrank/blob/main/CONTRIBUTING.rst>`_ for development.
MIT licensed.

.. |Build Status| image:: https://github.com/adamtheturtle/sphinx-hackerrank/actions/workflows/ci.yml/badge.svg?branch=main
   :target: https://github.com/adamtheturtle/sphinx-hackerrank/actions
.. |PyPI| image:: https://badge.fury.io/py/sphinx-hackerrank.svg
   :target: https://badge.fury.io/py/sphinx-hackerrank
