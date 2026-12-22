"""Run generated projects in a subprocess to check that they actually work."""

import os
import subprocess
import sys

import pytest
from typer.testing import CliRunner

from django_new.cli import typer_app as app
from tests.assertions import assert_file, assert_file_missing, assert_folder

runner = CliRunner(catch_exceptions=False)

GET_STATUS = """
import django; django.setup()
from django.test import Client
response = Client(headers={"host": "localhost"}).get("%s")
print(response.status_code, response.content.decode()[:100])
"""


@pytest.fixture(autouse=True)
def no_formatter(monkeypatch):
    """Projects should be correct without ruff or black."""
    monkeypatch.setattr("django_new.formatters.python.shutil.which", lambda _: None)


def create(path, *args):
    result = runner.invoke(app, [args[0], str(path), *args[1:]])
    assert result.exit_code == 0, result.output

    return result


def run_python(path, code, settings="config.settings", **env):
    environ = {k: v for k, v in os.environ.items() if k not in ("DEBUG", "SECRET_KEY", "ALLOWED_HOSTS")}
    result = subprocess.run(  # noqa: S603
        [sys.executable, "-c", code],
        cwd=path,
        env={**environ, "DJANGO_SETTINGS_MODULE": settings, **env},
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr

    return result.stdout.strip()


def test_web(temp_path):
    create(temp_path, "site", "--web")

    assert run_python(temp_path, GET_STATUS % "/") == "200 Hello from web!"
    assert_file(temp_path / "config/settings.py", "    'django.contrib.staticfiles',\n    \"web.apps.WebConfig\",\n]")
    assert_file(
        temp_path / "config/urls.py", '    path(\'admin/\', admin.site.urls),\n    path("", include("web.urls")),'
    )


def test_add_apps_to_existing_project(temp_path):
    create(temp_path, "site", "--web")
    create(temp_path, "blog", "--web")
    create(temp_path, "v1", "--api")

    assert run_python(temp_path, GET_STATUS % "/") == "200 Hello from web!"
    assert run_python(temp_path, GET_STATUS % "/blog/") == "200 Hello from blog!"
    assert_file(temp_path / "config/urls.py", 'path("v1/", include("v1.urls"))')


def test_urlpatterns_is_not_a_list(temp_path):
    """The app is still created when the project's urls can't be updated."""
    create(temp_path, "site", "--project")
    urls = temp_path / "config/urls.py"
    original = "from django.urls import path\n\nurlpatterns = tuple()\n"
    urls.write_text(original)

    result = create(temp_path, "blog", "--web")

    assert "manually" in result.stderr
    assert urls.read_text() == original
    assert_file(temp_path / "config/settings.py", "blog.apps.BlogConfig")


def test_minimal_web(temp_path):
    create(temp_path, "mini", "--minimal", "--web")

    assert run_python(temp_path, GET_STATUS % "/", settings="mini.settings") == "200 Hello from mini!"
    assert_folder(temp_path / "static/css")
    assert_file(temp_path / "tests/mini/__init__.py")
    assert_file_missing(temp_path / "mini/tests")
    assert_file_missing(temp_path / "mini/mini")


@pytest.mark.parametrize(
    ("flag", "exists", "missing"),
    [("--api", "views.py", "tasks.py"), ("--data", "models.py", "views.py"), ("--worker", "tasks.py", "views.py")],
)
def test_minimal_types(temp_path, flag, exists, missing):
    create(temp_path, "mini", "--minimal", flag)

    run_python(temp_path, "import django; django.setup(); import mini.urls", settings="mini.settings")
    assert_file(temp_path / "mini" / exists)
    assert_file_missing(temp_path / "mini" / missing)


def test_settings_from_environment(temp_path):
    result = create(temp_path, "site", "--project")
    code = "from django.conf import settings as s; print(s.DEBUG, s.ALLOWED_HOSTS, s.SECRET_KEY[:15])"

    assert run_python(temp_path, code) == "True [] django-insecure"
    actual = run_python(temp_path, code, DEBUG="False", ALLOWED_HOSTS="a.com, b.com", SECRET_KEY="secret")
    assert actual == "False ['a.com', 'b.com'] secret"

    assert_file(temp_path / ".env", "DEBUG=True", "SECRET_KEY='")
    assert_file(temp_path / ".gitignore", ".env")
    assert "--env-file .env" in " ".join(result.output.split())
