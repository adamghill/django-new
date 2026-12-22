import pytest

from django_new.transformer.operations.python import AddFunctionCall

FUNCTION = "def check():\n    pass\n"


def test_called_after_docstring():
    content = 'import os\n\n\ndef main():\n    """Docs."""\n    run()\n'
    expected = 'import os\n\n\ndef check():\n    pass\n\n\ndef main():\n    """Docs."""\n    check()\n    run()\n'

    assert AddFunctionCall(FUNCTION, caller="main").apply(content) == expected


def test_called_without_docstring():
    actual = AddFunctionCall(FUNCTION, caller="main").apply("def main():\n    run()\n")

    assert "def main():\n    check()\n    run()\n" in actual


def test_missing_caller():
    with pytest.raises(ValueError, match="Function 'main' not found"):
        AddFunctionCall(FUNCTION, caller="main").apply("A = 1\n")
