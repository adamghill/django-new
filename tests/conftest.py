import sys
import tempfile
from pathlib import Path
from typing import Any

import _pytest.config
import _pytest.pathlib
import django
import pytest
import typeguard
import typer
from django.conf import settings
from pyfakefs.fake_pathlib import FakePathlibPathModule

# Monkeypatch _pytest.pathlib.bestrelpath to avoid ValueError with pyfakefs
# Only needed when there is an error
original_bestrelpath = _pytest.pathlib.bestrelpath


def _check_typer_context(value, origin_type, args, memo):
    if not isinstance(value, typer.Context.__base__):
        raise typeguard.TypeCheckError("is not a click context")


def _lookup_typer_context(origin_type, args, extras):
    return _check_typer_context if origin_type is typer.Context else None


# Typer passes click's `Context` to a `typer.Context`, which is a subclass of it
typeguard.checker_lookup_functions.insert(0, _lookup_typer_context)


def patched_bestrelpath(directory, base):
    try:
        return original_bestrelpath(directory, base)
    except ValueError:
        return str(directory)


_pytest.pathlib.bestrelpath = patched_bestrelpath
_pytest.config.bestrelpath = patched_bestrelpath

# pyfakefs' stand-in for `Path` doesn't support `Path | None`, which typeguard evaluates
FakePathlibPathModule.__or__ = FakePathlibPathModule.__ror__ = lambda self, other: Any


@pytest.fixture
def temp_path():
    with tempfile.TemporaryDirectory() as folder:
        yield Path(folder)


def pytest_addoption(parser):
    parser.addoption(
        "--real-fs",
        action="store_true",
        default=False,
        help="Use the real filesystem instead of pyfakefs",
    )


@pytest.fixture
def fake_fs(fs, request):
    """Configure pyfakefs to allow access to real files as needed.

    This fixture extends the standard pyfakefs `fs` fixture to:
    1. Skip patching Django modules so management commands work
    2. Allow access to the real django_new package files for templates
    3. Allow access to the real tests package files
    """

    if request.config.getoption("--real-fs"):
        fs.pause()

    # Get the project root directory (parent of tests/)
    project_root = Path(__file__).parent.parent

    # Add the Python installation directory so Django management commands work
    environment = Path(sys.prefix)
    python_lib = environment / "lib"
    fs.add_real_directory(
        str(python_lib),
        read_only=True,
    )

    python_bin = environment / "bin"
    fs.add_real_directory(
        str(python_bin),
        read_only=True,
    )

    # Allow access to the django_new package so templates can be read
    django_new_src = project_root / "src" / "django_new"
    fs.add_real_directory(
        str(django_new_src),
        read_only=True,
    )

    # Allow access to the tests directory so templates can be read
    tests_src = project_root / "tests"
    fs.add_real_directory(
        str(tests_src),
        read_only=True,
    )

    return fs


def pytest_configure():
    if not settings.configured:
        settings.configure(
            DATABASES={
                "default": {
                    "ENGINE": "django.db.backends.sqlite3",
                    "NAME": ":memory:",
                }
            },
            INSTALLED_APPS=[
                "django.contrib.auth",
                "django.contrib.contenttypes",
                "django.contrib.sessions",
                "django.contrib.sites",
                "django.contrib.messages",
                "django.contrib.staticfiles",
            ],
            MIDDLEWARE=[
                "django.middleware.security.SecurityMiddleware",
                "django.contrib.sessions.middleware.SessionMiddleware",
                "django.middleware.common.CommonMiddleware",
                "django.middleware.csrf.CsrfViewMiddleware",
                "django.contrib.auth.middleware.AuthenticationMiddleware",
                "django.contrib.messages.middleware.MessageMiddleware",
                "django.middleware.clickjacking.XFrameOptionsMiddleware",
            ],
            TEMPLATES=[
                {
                    "BACKEND": "django.template.backends.django.DjangoTemplates",
                    "DIRS": [],
                    "APP_DIRS": True,
                    "OPTIONS": {
                        "context_processors": [
                            "django.template.context_processors.debug",
                            "django.template.context_processors.request",
                            "django.contrib.auth.context_processors.auth",
                            "django.contrib.messages.context_processors.messages",
                        ],
                    },
                },
            ],
        )
        django.setup()
