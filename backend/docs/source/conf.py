# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

# -- Project information -----------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#project-information

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

project = "ProjetoTP2"
copyright = "2026, Vitor Souza, Gabriel Targino, Rodrigo de Oliveira, Bianca Tavares"
author = "Vitor Souza, Gabriel Targino, Rodrigo de Oliveira, Bianca Tavares"
release = "0.1.0"

# -- General configuration ---------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#general-configuration

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
]

autodoc_typehints = "description"
nitpick_ignore = [
    ("py:class", "flask.app.Flask"),
    ("py:class", "flask.wrappers.Response"),
    ("py:class", "sqlite3.Connection"),
    ("py:class", "sqlite3.Row"),
    ("py:class", "datetime.date"),
]

templates_path: list[str] = []
exclude_patterns: list[str] = []

language = "pt_BR"

# -- Options for HTML output -------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#options-for-html-output

html_theme = "alabaster"
html_static_path: list[str] = []
