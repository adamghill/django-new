from pathlib import Path

from django_new.transformer import Transformation


class DummyTransformation(Transformation):
    def __init__(self, root_path: Path):
        super().__init__(root_path, skip_formatting=True)

    def forwards(self):
        # Create a dummy file
        (self.root_path / "dummy.txt").write_text("dummy")

    def backwards(self):
        (self.root_path / "dummy.txt").unlink(missing_ok=True)
