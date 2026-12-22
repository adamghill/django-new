import tomllib
from unittest.mock import patch

from typer.testing import CliRunner

from django_new.cli import typer_app as app

runner = CliRunner()


@patch("django_new.formatters.python.format_string", side_effect=lambda x: x)
def test_install_whitenoise(mock_format_string, fake_fs, temp_path):
    name = "new_project"
    result = runner.invoke(app, [name, str(temp_path), "--project"])
    assert result.exit_code == 0

    # Verify whitenoise was not installed
    pyproject = temp_path / "pyproject.toml"
    assert pyproject.exists()
    content = pyproject.read_text()
    data = tomllib.loads(content)
    dependencies = data.get("project", {}).get("dependencies", [])
    assert not any("whitenoise" in dep for dep in dependencies)

    settings = temp_path / "config" / "settings.py"
    assert settings.exists()
    settings_content = settings.read_text()
    assert "whitenoise.runserver_nostatic" not in settings_content
    assert "whitenoise.middleware.WhiteNoiseMiddleware" not in settings_content

    # Verify markdown file was created
    docs_dir = temp_path / "django_new" / "md"
    assert docs_dir.exists()
    assert len(list(docs_dir.glob("*.md"))) == 1

    # Now run the install command
    result = runner.invoke(app, [str(temp_path), "--install=whitenoise"])
    assert result.exit_code == 0

    # Verify whitenoise was installed
    pyproject = temp_path / "pyproject.toml"
    assert pyproject.exists()
    content = pyproject.read_text()
    data = tomllib.loads(content)
    dependencies = data.get("project", {}).get("dependencies", [])
    assert "whitenoise==6.6.0" in dependencies

    # Verify settings were updated
    # Note: We are not checking for exact formatting since we mocked the formatter
    settings = temp_path / "config" / "settings.py"
    assert settings.exists()
    settings_content = settings.read_text()
    assert (
        '"whitenoise.runserver_nostatic"' in settings_content or "'whitenoise.runserver_nostatic'" in settings_content
    )
    assert (
        '"whitenoise.middleware.WhiteNoiseMiddleware"' in settings_content
        or "'whitenoise.middleware.WhiteNoiseMiddleware'" in settings_content
    )

    # Verify markdown file was created
    docs_dir = temp_path / "django_new" / "md"
    assert docs_dir.exists()
    assert len(list(docs_dir.glob("*.md"))) == 2
