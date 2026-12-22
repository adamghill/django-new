import pytest

from django_new.transformer.operations.python import AssignVariable


def test_replaces_value_and_keeps_comments():
    actual = AssignVariable("DEBUG", "False").apply("# Warning\nDEBUG = True  # dev\n")

    assert actual == "# Warning\nDEBUG = False  # dev\n"


def test_ignores_nested_variables():
    actual = AssignVariable("A", "2").apply("A = 1\n\n\nclass B:\n    A = 1\n")

    assert actual == "A = 2\n\n\nclass B:\n    A = 1\n"


def test_missing_variable():
    with pytest.raises(ValueError, match="Variable 'A' not found"):
        AssignVariable("A", "2").apply("B = 1\n")
