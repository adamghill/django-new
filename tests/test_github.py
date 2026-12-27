import io
import zipfile
from pathlib import Path
from urllib.error import HTTPError, URLError

import pytest
from typer.testing import CliRunner

from django_new.cli import typer_app as app
from django_new.github import GitHubStarter, local_starter

runner = CliRunner()


@pytest.fixture
def github(monkeypatch):
    """Answer downloads with a repository that has two starters, and keep track of the URLs."""

    class GitHub:
        urls: list = []
        error = None
        files = {
            "README.md": "The repo",
            "one/manage.py": "# {{ project_name }} one\n",
            "one/templates/index.html": "{{ title }}",
            "two/manage.py": "# two",
            "docs/index.md": "",
        }
        content = None

        def urlopen(self, request, timeout):
            self.urls.append(request.full_url)

            if self.error:
                raise self.error

            buffer = io.BytesIO()

            with zipfile.ZipFile(buffer, "w") as archive:
                for name, content in self.files.items():
                    archive.writestr(f"repo-abc123/{name}", content)

            return io.BytesIO(buffer.getvalue() if self.content is None else self.content)

    fake = GitHub()
    fake.urls = []
    monkeypatch.setattr("django_new.github.urlopen", fake.urlopen)

    return fake


def create(path, starter):
    result = runner.invoke(
        app, ["mysite", str(path / "mysite"), "--starter", starter], catch_exceptions=False
    )

    # The console wraps long lines
    return result.exit_code, " ".join(result.output.split())


@pytest.mark.parametrize(
    ("starter", "expected"),
    [
        ("owner/repo", GitHubStarter("owner", "repo")),
        ("owner/repo/", GitHubStarter("owner", "repo")),
        ("owner/repo@1.0", GitHubStarter("owner", "repo", version="1.0")),
        ("my-org/my.repo/kit", GitHubStarter("my-org", "my.repo", "kit")),
        ("owner/repo/kits/one/", GitHubStarter("owner", "repo", "kits/one")),
        ("owner/repo/kit@feature/new", GitHubStarter("owner", "repo", "kit", "feature/new")),
    ],
)
def test_parse(starter, expected):
    assert GitHubStarter.parse(starter) == expected


@pytest.mark.parametrize(
    "starter",
    [
        "repo",
        "/owner/repo",
        "./owner/repo",
        "../owner/repo",
        "~/owner/repo",
        "owner/..",
        "owner/repo/../other",
        "owner/repo//kit",
        "owner/repo@",
        "https://github.com/owner/repo/archive/main.zip",
        "file:///owner/repo",
        "C:\\owner\\repo",
        "git@github.com:owner/repo",
    ],
)
def test_parse_other_values(starter):
    assert GitHubStarter.parse(starter) is None


def test_url():
    assert (
        GitHubStarter.parse("owner/repo/kit").url
        == "https://github.com/owner/repo/archive/HEAD.zip"
    )
    assert (
        GitHubStarter.parse("owner/repo/kit@v1").url
        == "https://github.com/owner/repo/archive/v1.zip"
    )


def test_folder(temp_path, github):
    exit_code, output = create(temp_path, "owner/repo/one")

    assert exit_code == 0, output
    assert (temp_path / "mysite/manage.py").read_text() == "# mysite one\n"
    assert (temp_path / "mysite/templates/index.html").read_text() == "{{ title }}"
    assert not (temp_path / "mysite/two").exists()
    assert "The repo" not in (temp_path / "mysite/README.md").read_text()


def test_whole_repo(temp_path, github):
    github.files = {"manage.py": "# {{ project_name }}\n"}
    exit_code, output = create(temp_path, "owner/repo@v1")

    assert exit_code == 0, output
    assert github.urls == ["https://github.com/owner/repo/archive/v1.zip"]
    assert (temp_path / "mysite/manage.py").read_text() == "# mysite\n"


def test_local_path_is_first(temp_path, github, monkeypatch):
    (temp_path / "owner/repo/one").mkdir(parents=True)
    (temp_path / "owner/repo/one/manage.py").write_text("# local\n")
    monkeypatch.chdir(temp_path)
    exit_code, output = create(temp_path, "owner/repo/one")

    assert exit_code == 0, output
    assert (temp_path / "mysite/manage.py").read_text() == "# local\n"
    assert github.urls == []


def test_download_is_deleted(github):
    with local_starter("owner/repo/one") as starter:
        assert (Path(starter) / "manage.py").exists()

    assert not Path(starter).parent.parent.exists()


def test_missing_repo(temp_path, github):
    github.error = HTTPError("", 404, "Not Found", None, io.BytesIO())
    exit_code, output = create(temp_path, "owner/repo/one@v1")

    assert exit_code == 1
    assert (
        "no local path with that name, and owner/repo@v1 isn't a public GitHub repository or version"
        in output
    )


def test_missing_folder(temp_path, github):
    exit_code, output = create(temp_path, "owner/repo/three")

    assert exit_code == 1
    assert "There is no three folder in owner/repo. Folders with a manage.py: one, two." in output


@pytest.mark.parametrize(
    "error",
    [HTTPError("", 500, "Oops", None, io.BytesIO()), URLError("Oops"), TimeoutError("Oops")],
)
def test_failed_download(temp_path, github, error):
    github.error = error
    exit_code, output = create(temp_path, "owner/repo")

    assert exit_code == 1
    assert "Couldn't download https://github.com/owner/repo/archive/HEAD.zip" in output
    assert "Oops" in output


@pytest.mark.parametrize("content", [b"not a zip", b""])
def test_broken_archive(temp_path, github, content):
    github.content = content
    exit_code, output = create(temp_path, "owner/repo")

    assert exit_code == 1
    assert "Couldn't unpack" in output


def test_archive_cannot_write_outside_of_folder(temp_path, github):
    github.files = {"manage.py": "", "../../../evil.py": ""}
    exit_code, output = create(temp_path, "owner/repo")

    assert exit_code == 1
    assert "Couldn't unpack" in output
