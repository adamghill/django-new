import pytest

from django_new.transformer import Transformation
from django_new.transformer.operations.python import AppendToList


@pytest.fixture
def transformation(fake_fs, temp_path):
    return Transformation(root_path=temp_path, skip_formatting=True)


def test_assert_path_is_valid_with_nonexistent_file(transformation, temp_path):
    """Test that assert_path_is_valid raises error for nonexistent file"""
    with pytest.raises(FileNotFoundError, match="File not found"):
        transformation.assert_path_is_valid(temp_path / "nonexistent.py")


def test_assert_path_outside_root_raises_error(transformation, temp_path):
    """Test that assert_path_is_valid raises error for paths outside root"""
    outside_path = temp_path.parent / "outside.py"
    outside_path.write_text("# test")

    with pytest.raises(ValueError, match="not within the project root"):
        transformation.assert_path_is_valid(outside_path)


def test_modify_file_with_invalid_operation(transformation, temp_path):
    """Test that modify_file raises error when the operation cannot handle the file"""
    test_file = temp_path / "test.toml"
    test_file.write_text("TEST_LIST = []")

    with pytest.raises(ValueError, match="cannot handle file"):
        transformation.modify_file(
            path=test_file, operation=AppendToList(name="TEST_LIST", value='"item"')
        )

    assert test_file.read_text() == "TEST_LIST = []"


def test_modify_file_with_absolute_path(transformation, temp_path):
    """Test modify_file with an absolute path"""
    test_file = temp_path / "test.py"
    test_file.write_text("TEST_LIST = []")

    transformation.modify_file(
        path=test_file, operation=AppendToList(name="TEST_LIST", value='"item"')
    )

    assert test_file.read_text() == 'TEST_LIST = ["item"]'


def test_modify_file_with_relative_path(transformation, temp_path):
    """Test modify_file resolves relative paths correctly"""
    test_file = temp_path / "test.py"
    test_file.write_text("TEST_LIST = []")

    transformation.modify_file(
        path="test.py", operation=AppendToList(name="TEST_LIST", value='"item"')
    )

    assert test_file.read_text() == 'TEST_LIST = ["item"]'
