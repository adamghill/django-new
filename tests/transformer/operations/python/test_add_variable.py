import pytest

from django_new.transformer.operations.python import AddVariable


def test_adds_after_variable():
    actual = AddVariable("B", "2", after="A").apply("A = 1\n\n# Comment\nC = 3\n")

    assert actual == "A = 1\nB = 2\n\n# Comment\nC = 3\n"


def test_missing_variable():
    with pytest.raises(ValueError, match="Variable 'A' not found"):
        AddVariable("B", "2", after="A").apply("C = 3\n")
