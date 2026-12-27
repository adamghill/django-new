from pathlib import Path

from django_new.transformer.operations import Operation


class Transformation:
    """Applies operations to files inside of a project."""

    def __init__(self, root_path: Path, *, skip_formatting: bool = False):
        self.root_path = Path(root_path)
        self.skip_formatting = skip_formatting

    def assert_path_is_valid(self, path: Path):
        if not path.exists():
            raise FileNotFoundError(f"File not found: {path}")

        # Check if the path is within the root directory
        try:
            path.relative_to(self.root_path.resolve())
        except ValueError as e:
            raise ValueError(
                f"Path '{path}' is not within the project root '{self.root_path}'"
            ) from e

    def get_path(self, path: str | Path) -> Path:
        path = (self.root_path / path).resolve()
        self.assert_path_is_valid(path)

        return path

    def modify_file(self, path: str | Path, operation: Operation):
        """Apply an operation to a file"""

        path = self.get_path(path)

        if not operation.can_handle(path):
            raise ValueError(f"Operation {type(operation).__name__} cannot handle file {path}")

        new_content = operation.apply(path.read_text())

        if not self.skip_formatting:
            new_content = operation.format(new_content)

        path.write_text(new_content)
