import logging
import re
import tempfile
from collections.abc import Generator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen
from zipfile import BadZipFile

from django.core.exceptions import SuspiciousOperation
from django.core.management.base import CommandError
from django.utils.archive import ArchiveException, extract

logger = logging.getLogger(__name__)

TIMEOUT_SECONDS = 30

# owner/repo, owner/repo/folder, or either one with @version at the end
STARTER_PATTERN = re.compile(
    r"(?P<owner>[a-z0-9][a-z0-9-]*)/(?P<repo>[\w.-]+)(?:/(?P<folder>[^@:\\]+?))?/?(?:@(?P<version>[\w./+-]+))?",
    re.IGNORECASE | re.ASCII,
)


@dataclass(frozen=True)
class GitHubStarter:
    """A starter in a GitHub repository, or in a folder of one."""

    owner: str
    repo: str
    folder: str = ""
    version: str = ""

    @classmethod
    def parse(cls, starter: str) -> "GitHubStarter | None":
        """Parse `owner/repo/folder@version`. Anything else, like a URL, is `None`."""

        match = STARTER_PATTERN.fullmatch(starter)

        if match is None:
            return None

        parts = match.groupdict(default="")

        if any(
            part in ("", ".", "..")
            for part in [parts["repo"], *(parts["folder"] or "-").split("/")]
        ):
            return None

        return cls(**parts)

    @property
    def name(self) -> str:
        """The repository and version, without the folder."""

        return f"{self.owner}/{self.repo}" + (f"@{self.version}" if self.version else "")

    @property
    def url(self) -> str:
        # `HEAD` is the latest commit of the default branch
        return f"https://github.com/{self.owner}/{self.repo}/archive/{quote(self.version or 'HEAD')}.zip"

    def download(self, path: Path) -> Path:
        """Download the repository into `path` and return the folder of the starter."""

        archive_path = path / "repo.zip"
        repo_path = path / "repo"
        logger.debug(f"Download {self.url}")

        try:
            request = Request(self.url, headers={"User-Agent": "django-new"})  # noqa: S310 - always https://github.com

            with urlopen(request, timeout=TIMEOUT_SECONDS) as response:  # noqa: S310 - always https://github.com
                archive_path.write_bytes(response.read())
        except HTTPError as e:
            if e.code == 404:
                raise CommandError(
                    f"Couldn't find a starter: there is no local path with that name, and {self.name} "
                    "isn't a public GitHub repository or version."
                ) from e

            raise CommandError(f"Couldn't download {self.url}: {e}") from e
        except OSError as e:
            raise CommandError(f"Couldn't download {self.url}: {e}") from e

        try:
            extract(str(archive_path), str(repo_path))
        except (ArchiveException, BadZipFile, SuspiciousOperation, OSError) as e:
            raise CommandError(f"Couldn't unpack {self.url}: {e}") from e

        starter_path = repo_path / self.folder

        if not starter_path.is_dir():
            message = f"There is no {self.folder} folder in {self.name}."

            if starters := sorted(path.parent.name for path in repo_path.glob("*/manage.py")):
                message += f" Folders with a manage.py: {', '.join(starters)}."

            raise CommandError(message)

        return starter_path


@contextmanager
def local_starter(starter: str) -> Generator[str, None, None]:
    """Download a starter from GitHub if needed, because `startproject` can't use a folder inside of an archive.

    Local paths take precedence. They are returned without changes, and so are URLs.
    """

    github_starter = None if Path(starter).expanduser().exists() else GitHubStarter.parse(starter)

    if github_starter is None:
        yield starter
        return

    with tempfile.TemporaryDirectory(prefix="django_new_") as folder:
        yield str(github_starter.download(Path(folder)))
