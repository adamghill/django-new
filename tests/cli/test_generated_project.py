"""Run generated projects in a subprocess to check that they actually work."""

import os
import subprocess
import sys

import django
import pytest

from django_new.cli import typer_app as app
from tests.assertions import assert_file, assert_file_missing, assert_folder
from tests.runner import Runner

runner = Runner()

GET_STATUS = """
import django; django.setup()
from django.test import Client
response = Client(headers={"host": "localhost"}).get("%s")
print(response.status_code, response.headers.get("Location") or response.content.decode()[:100])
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
    environ = {
        k: v for k, v in os.environ.items() if k not in ("DEBUG", "SECRET_KEY", "ALLOWED_HOSTS")
    }
    result = subprocess.run(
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
    assert_file(
        temp_path / "config/settings.py",
        "    'django.contrib.staticfiles',\n    \"web.apps.WebConfig\",\n]",
    )
    assert_file(
        temp_path / "config/urls.py",
        '    path(\'admin/\', admin.site.urls),\n    path("", include("web.urls")),',
    )


def test_api(temp_path):
    create(temp_path, "shop", "--api")

    assert run_python(temp_path, GET_STATUS % "/api/") == '200 {"message": "Hello from api!"}'
    # Temporary, because browsers cache permanent redirects
    assert run_python(temp_path, GET_STATUS % "/") == "302 /api/"


def test_add_apps_to_existing_project(temp_path):
    create(temp_path, "site", "--web")
    create(temp_path, "blog", "--web")
    create(temp_path, "v1", "--api")

    assert run_python(temp_path, GET_STATUS % "/") == "200 Hello from web!"
    assert run_python(temp_path, GET_STATUS % "/blog/") == "200 Hello from blog!"
    assert run_python(temp_path, GET_STATUS % "/v1/") == '200 {"message": "Hello from v1!"}'
    assert "RedirectView" not in (temp_path / "config/urls.py").read_text()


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


def test_installed_apps_is_not_a_list(temp_path):
    """The app is still created when `INSTALLED_APPS` can't be updated."""
    create(temp_path, "site", "--project")
    settings = temp_path / "config/settings.py"
    original = settings.read_text().replace("INSTALLED_APPS = [", "INSTALLED_APPS = [] + [")
    settings.write_text(original)

    result = create(temp_path, "blog", "--data")

    assert "blog.apps.BlogConfig" in " ".join(result.stderr.split())
    assert "manually" in result.stderr
    assert settings.read_text() == original
    assert_file(temp_path / "blog/models.py")


def test_split_settings(temp_path):
    """The app is still created when the project doesn't have a `settings.py`."""
    create(temp_path, "site", "--project")
    settings = temp_path / "config/settings"
    settings.mkdir()
    (temp_path / "config/settings.py").rename(settings / "base.py")
    (settings / "__init__.py").write_text("from .base import *\n")
    original = (settings / "base.py").read_text()

    result = create(temp_path, "blog", "--web")
    output = " ".join(result.stderr.split())

    assert 'Add this to `INSTALLED_APPS` manually: "blog.apps.BlogConfig"' in output
    assert "STATICFILES_DIRS" in output
    assert (settings / "base.py").read_text() == original
    assert_file(temp_path / "blog/models.py")


def test_project_without_config_folder(temp_path):
    """`startproject` puts the project-level files in a folder with the name of the project."""
    create(temp_path, "site", "--project")
    (temp_path / "config").rename(temp_path / "mysite")

    result = create(temp_path, "blog", "--web")
    output = " ".join(result.stderr.split())

    assert 'Add this to `INSTALLED_APPS` manually: "blog.apps.BlogConfig"' in output
    assert 'Add this to `urlpatterns` manually: path("blog/", include("blog.urls"))' in output
    assert_file(temp_path / "blog/urls.py")
    assert_file_missing(temp_path / "config/urls.py")


def test_app_without_project_has_no_messages(temp_path):
    result = create(temp_path, "blog", "--app")

    assert "manually" not in result.stderr


def test_minimal_web(temp_path):
    create(temp_path, "mini", "--minimal", "--web")

    assert (
        run_python(temp_path, GET_STATUS % "/", settings="mini.settings") == "200 Hello from mini!"
    )
    assert_folder(temp_path / "static/css")
    assert_file(temp_path / "tests/mini/__init__.py")
    assert_file_missing(temp_path / "mini/tests")
    assert_file_missing(temp_path / "mini/mini")


def test_minimal_api(temp_path):
    create(temp_path, "mini", "--minimal", "--api")

    actual = run_python(temp_path, GET_STATUS % "/", settings="mini.settings")
    assert actual == '200 {"message": "Hello from mini!"}'


@pytest.mark.parametrize(
    ("flag", "exists", "missing"),
    [
        ("--api", "views.py", "tasks.py"),
        ("--data", "models.py", "views.py"),
        ("--worker", "tasks.py", "views.py"),
    ],
)
def test_minimal_types(temp_path, flag, exists, missing):
    create(temp_path, "mini", "--minimal", flag)

    run_python(
        temp_path, "import django; django.setup(); import mini.urls", settings="mini.settings"
    )
    assert_file(temp_path / "mini" / exists)
    assert_file_missing(temp_path / "mini" / missing)


def test_settings_from_environment(temp_path):
    result = create(temp_path, "site", "--project")
    code = (
        "from django.conf import settings as s; print(s.DEBUG, s.ALLOWED_HOSTS, s.SECRET_KEY[:15])"
    )

    assert run_python(temp_path, code) == "True [] django-insecure"
    actual = run_python(
        temp_path, code, DEBUG="False", ALLOWED_HOSTS="a.com, b.com", SECRET_KEY="secret"
    )
    assert actual == "False ['a.com', 'b.com'] secret"

    assert_file(temp_path / ".env", "# Not loaded automatically", "DEBUG=True", "SECRET_KEY='")
    assert_file(temp_path / ".gitignore", ".env")
    assert "--env-file .env" in " ".join(result.output.split())


FIND_STATIC = """
import django; django.setup()
from django.contrib.staticfiles import finders
from django.core.management import call_command
print(bool(finders.find("css/site.css")))
call_command("check", fail_level="WARNING")
"""


@pytest.mark.parametrize(
    ("args", "settings"), [((), "config.settings"), (("--minimal",), "mini.settings")]
)
def test_static_files_are_found(temp_path, args, settings):
    create(temp_path, "mini", "--web", *args)
    (temp_path / "static/css/site.css").write_text("")

    assert run_python(temp_path, FIND_STATIC, settings=settings).startswith("True")


def test_second_web_app_does_not_change_static_settings(temp_path):
    create(temp_path, "site", "--web")
    create(temp_path, "blog", "--web")

    assert (temp_path / "config/settings.py").read_text().count("STATICFILES_DIRS") == 1


def test_customized_static_settings_are_kept(temp_path):
    create(temp_path, "site", "--project")
    settings = temp_path / "config/settings.py"
    settings.write_text(settings.read_text() + 'STATIC_ROOT = BASE_DIR / "static"\n')

    result = create(temp_path, "blog", "--web")

    assert "STATICFILES_DIRS" not in settings.read_text()
    assert "STATICFILES_DIRS" in result.stderr


@pytest.mark.parametrize(
    "args", [("--web",), ("--api",), ("--minimal", "--web"), ("--minimal", "--api")]
)
def test_generated_tests_pass(temp_path, args):
    create(temp_path, "mini", *args)
    environ = {
        k: v
        for k, v in os.environ.items()
        if k != "DJANGO_SETTINGS_MODULE" and not k.startswith("PYTEST_")
    }

    result = subprocess.run(
        [sys.executable, "-m", "pytest"],
        cwd=temp_path,
        env=environ,
        capture_output=True,
        text=True,
        check=False,
    )

    # Without a settings module, `pytest-django` skips the test instead of failing
    assert result.returncode == 0, result.stdout
    assert "1 passed" in result.stdout


def test_no_test_for_app_in_existing_project(temp_path):
    create(temp_path, "mysite", "--project")
    create(temp_path, "shop", "--api")

    assert_file(temp_path / "tests/shop/__init__.py")
    assert_file_missing(temp_path / "tests/shop/test_views.py")


def test_starter_does_not_guess_settings_module(temp_path):
    starter = temp_path / "starter"
    starter.mkdir()
    (starter / "manage.py").write_text("")
    create(temp_path / "mysite", "mysite", "--starter", str(starter))

    pyproject = temp_path / "mysite/pyproject.toml"
    assert_file(pyproject, '"pytest-django>=4.11"')
    assert "[tool.pytest]" not in pyproject.read_text()


def test_starter_variables_are_replaced(temp_path):
    starter = temp_path / "starter"
    (starter / "templates").mkdir(parents=True)
    (starter / "manage.py").write_text("# {{ project_name }}\n")
    (starter / "pyproject.toml").write_text('[project]\nname = "{{ project_name }}"\n')
    (starter / "README.md").write_text("# {{ project_name }}\n")
    (starter / "templates/index.html").write_text("{{ project_name }}\n")
    create(temp_path / "mysite", "mysite", "--starter", str(starter))

    project = temp_path / "mysite"
    assert (project / "manage.py").read_text() == "# mysite\n"
    assert (project / "pyproject.toml").read_text() == '[project]\nname = "mysite"\n'
    assert (project / "README.md").read_text() == "# mysite\n"
    # HTML templates are rendered by the new project, not when it is created
    assert (project / "templates/index.html").read_text() == "{{ project_name }}\n"


def create_from_starter(path, files, *args):
    for name, content in files.items():
        file = path / "starter" / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(content)

    result = create(path / "mysite", "mysite", "--starter", str(path / "starter"), *args)

    return " ".join(result.stderr.split())


def test_starter_unknown_variables(temp_path):
    files = {
        "manage.py": "# {{ project_name }} {{ secret_key }} {{ django_version }}\n",
        "project_name/settings.py-tpl": "DEBUG = {{ debug }}\n",
        "README.md": "{{ author }} {{ author }} {{ user.email }}\n",
        "templates/index.html": "{{ title }}\n",
        ".github/ignored.py": "{{ ignored }}\n",
    }

    stderr = create_from_starter(temp_path, files)

    assert stderr.count("Unknown variable") == 3
    assert "Unknown variable `debug` in mysite/settings.py was left blank" in stderr
    assert "Unknown variable `author` in README.md was left blank" in stderr
    assert "Unknown variable `user.email` in README.md was left blank" in stderr
    assert_file(temp_path / "mysite/mysite/settings.py", "DEBUG = \n")


def test_starter_without_unknown_variables(temp_path):
    readme = (
        '{{ author|default:"me" }} {% for c in project_name %}{{ c }}{% endfor %} '
        "{% if email %}{{ email }}{% endif %} {% verbatim %}{{ example }}{% endverbatim %}\n"
    )

    assert create_from_starter(temp_path, {"manage.py": "", "README.md": readme}) == ""
    assert_file(temp_path / "mysite/README.md", "me mysite", "{{ example }}")


def test_starter_ignored_version_flags(temp_path):
    files = {"manage.py": "", "pyproject.toml": '[project]\nname = "x"\n'}

    stderr = create_from_starter(temp_path, files, "--python", ">=3.10", "--django", ">=5.2")

    assert "Ignored --python and --django because the starter has its own pyproject.toml" in stderr


@pytest.mark.parametrize(
    ("files", "args"),
    [
        ({"manage.py": "", "pyproject.toml": '[project]\nname = "x"\n'}, ()),
        ({"manage.py": ""}, ("--django", ">=5.2")),
    ],
)
def test_starter_no_version_warning(temp_path, files, args):
    assert create_from_starter(temp_path, files, *args) == ""


def test_starter_invalid_files(temp_path):
    starter = temp_path / "starter"
    (starter / "scripts").mkdir(parents=True)
    (starter / "manage.py").write_text("# {{ project_name }}\n")
    (starter / "scripts/check.py").write_text('import re\n\nre.match(rf"{{0,3}}[/a]", "")\n')
    (starter / "README.md").write_text("{% unknown [/b] %}\n")
    (starter / "latin.py").write_bytes(b"# \xe9\n")
    (starter / "index.html").write_text("{{0,3}}\n")

    result = runner.invoke(app, ["mysite", str(temp_path / "mysite"), "--starter", str(starter)])
    stderr = " ".join(result.stderr.split())

    assert result.exit_code == 1
    assert isinstance(result.exception, SystemExit)
    assert "scripts/check.py, line 3: Could not parse the remainder: ',3' from '0,3'" in stderr
    assert "README.md, line 1: Invalid block tag on line 1: 'unknown'" in stderr
    assert "latin.py: not a UTF-8 file" in stderr
    assert "index.html" not in stderr
    # Nothing is copied when a file is invalid
    assert list((temp_path / "mysite").iterdir()) == []


def test_project_structure_shows_hidden_files(temp_path):
    create(temp_path, "site", "--web")
    (temp_path / ".git").mkdir()
    (temp_path / ".git/HEAD").write_text("")
    (temp_path / ".DS_Store").write_text("")

    result = create(temp_path, "blog", "--web")
    summary = max((temp_path / "django_new/md").glob("*.md")).read_text()

    for output in (result.stdout, summary):
        assert "── .env\n" in output
        assert "── .gitignore\n" in output
        assert ".git\n" not in output
        assert "HEAD" not in output
        assert ".DS_Store" not in output


@pytest.mark.parametrize(
    "args", [("--project",), ("--app",), ("--starter", "tests/django-template")]
)
def test_minimal_with_incompatible_flag(temp_path, args):
    result = runner.invoke(app, ["mini", str(temp_path / "mini"), "--minimal", *args])

    assert result.exit_code == 1
    assert "Cannot use --minimal with --project, --app, or --starter" in result.stderr
    assert_file_missing(temp_path / "mini")


RUN_TASK = """
import django; django.setup()
from %s.tasks import add
print(add.enqueue(1, 2).return_value)
"""


@pytest.mark.skipif(django.VERSION < (6, 0), reason="django.tasks was added in Django 6.0")
@pytest.mark.parametrize(
    ("args", "name"), [((), "worker"), (("--minimal",), "mini"), (("--django", ">=6.0"), "worker")]
)
def test_worker_example_task(temp_path, args, name):
    create(temp_path, "mini", "--worker", *args)

    settings = "mini.settings" if name == "mini" else "config.settings"
    assert run_python(temp_path, RUN_TASK % name, settings=settings) == "3"


@pytest.mark.parametrize("args", [(), ("--minimal",)])
@pytest.mark.parametrize("django_version", [">=5.2,<6", "not a version"])
def test_worker_without_django_tasks(temp_path, args, django_version):
    create(temp_path, "mini", "--worker", "--django", django_version, *args)

    folder = "mini" if args else "worker"
    assert (temp_path / folder / "tasks.py").read_text() == ""


@pytest.mark.skipif(django.VERSION >= (6, 0), reason="Django 6.0 has django.tasks")
def test_worker_on_older_django(temp_path):
    create(temp_path, "mini", "--worker")

    assert (temp_path / "worker/tasks.py").read_text() == ""


def test_worker_in_existing_project(temp_path):
    """The project's version of Django is unknown."""
    create(temp_path, "site", "--project")
    create(temp_path, "jobs", "--worker")

    assert (temp_path / "jobs/tasks.py").read_text() == ""
