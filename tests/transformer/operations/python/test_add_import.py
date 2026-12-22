from django_new.transformer.operations.python import AddImport


def test_module():
    actual = AddImport("os").apply('"""Docs."""\n\nfrom pathlib import Path\n')

    assert "import os\n" in actual
    assert actual.startswith('"""Docs."""')


def test_name_is_merged():
    actual = AddImport("django.urls", "include").apply("from django.urls import path\n")

    assert actual == "from django.urls import include, path\n"


def test_already_imported():
    content = "from django.urls import include, path\n"

    assert AddImport("django.urls", "include").apply(content) == content
