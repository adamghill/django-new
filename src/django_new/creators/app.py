import logging
from pathlib import Path

from django_new.parser import get_class_name
from django_new.templater.django_template import TemplateFile, create_file
from django_new.transformer import Transformation
from django_new.transformer.operations.python import AddImport, AddVariable, AppendToList
from django_new.utils import call_command, project_can_use_django, stderr, stdout

logger = logging.getLogger(__name__)


CLASSIC_CONFIGURATION_PATH_NAME = "config"


class AppCreator:
    default_app_name: str | None = None

    def __init__(
        self,
        app_name: str | None,
        folder: Path,
        *,
        is_new_project: bool = False,
        minimal_root: Path | None = None,
        django_version: str | None = None,
    ):
        """Initialize the creator.

        Args:
            app_name: The name of the app (defaults to the default app name for the type of app)
            folder: The folder to create the app in
            is_new_project: Whether the app is the first one in a project that was just created
            minimal_root: The project's root folder when the app is being merged into a minimal project
            django_version: The new project's Django requirement, or `None` for an existing project, where it is unknown
        """

        if app_name is None:
            app_name = self.default_app_name

        if not app_name:
            raise ValueError("App name is unknown")

        self.app_name: str = app_name
        self.folder = folder
        self.is_new_project = is_new_project
        self.is_minimal = minimal_root is not None
        self.project_folder = minimal_root or folder
        self.django_version = django_version

    def create(self) -> None:
        """Create a new Django app."""

        logger.debug(f"Start creating app, {self.app_name}")

        logger.debug(f"Create app directory, {self.folder / self.app_name}, if it doesn't exist")
        (self.folder / self.app_name).mkdir(parents=True, exist_ok=True)

        call_command("startapp", self.app_name, self.folder / self.app_name)
        stdout(
            f" · [blue][link file://{self.folder / self.app_name}]{self.app_name}/[/blue] directory created"
        )

        # Remove tests.py in lieu of a root directory named tests
        (self.folder / self.app_name / "tests.py").unlink(missing_ok=True)

        # Create tests directory with __init__.py
        tests_dir = self.project_folder / "tests" / self.app_name
        tests_dir.mkdir(parents=True, exist_ok=True)
        (tests_dir / "__init__.py").touch(exist_ok=True)
        logger.debug(f"Created tests directory at {tests_dir}")
        stdout(f" · [blue][link file://{tests_dir}]tests/{self.app_name}/[/blue] directory created")

        settings_path = self.get_configuration_path("settings.py")
        apps_path = self.folder / self.app_name / "apps.py"

        if settings_path.exists():
            self.add_app_to_installed_apps(
                name=self.app_name, apps_path=apps_path, settings_path=settings_path
            )
        elif self.is_in_project():
            app_config_name = get_class_name(path=apps_path, base_class_name="AppConfig")
            stderr(
                f" · Could not find {settings_path}. "
                f'Add this to `INSTALLED_APPS` manually: "{self.app_name}.apps.{app_config_name}"'
            )

    def is_in_project(self) -> bool:
        """Whether the app is in a project, because an app can also be created without one."""

        return (self.project_folder / "manage.py").exists()

    def get_configuration_path(self, file_name: str) -> Path:
        """Get the path to a project-level file, looking in the "config" folder if it isn't in the root."""

        path = self.folder / file_name

        if path.exists():
            return path

        return self.folder / CLASSIC_CONFIGURATION_PATH_NAME / file_name

    def create_index_view(self, resource_path: str) -> None:
        """Replace the empty `views.py` from `startapp` with one that has an index view."""

        views_path = self.folder / self.app_name / "views.py"
        views_path.unlink(missing_ok=True)
        create_file(
            template_file=TemplateFile(views_path, {"app_name": self.app_name}),
            resource_path=resource_path,
        )

    def create_index_test(self, resource_path: str, url: str) -> None:
        """Create a test for the index view, so that a new project has a passing test to start from.

        Existing projects are skipped because they might not use `pytest`.
        """

        if not self.is_new_project and not self.is_minimal:
            return

        create_file(
            template_file=TemplateFile(
                self.project_folder / "tests" / self.app_name / "test_views.py",
                {"app_name": self.app_name, "url": url},
            ),
            resource_path=resource_path,
        )

    def add_urls_to_project(self, *, prefix: str | None = None) -> None:
        """Create the app's `urls.py` and include it in the project's `urls.py`.

        Minimal projects only have one `urls.py`, so the index view is added directly to it.

        Args:
            prefix: Where the app's URLs are included in the project (defaults to the app name)
        """

        if prefix is None:
            prefix = f"{self.app_name}/"

        if self.is_minimal:
            url = 'path("", views.index, name="index")'
            url_import = AddImport(self.app_name, "views")
        else:
            create_file(
                template_file=TemplateFile(
                    self.folder / self.app_name / "urls.py", {"app_name": self.app_name}
                ),
                resource_path="templates/app_template",
            )
            url = f'path("{prefix}", include("{self.app_name}.urls"))'
            url_import = AddImport("django.urls", "include")

        urls_path = self.get_configuration_path("urls.py")

        if not urls_path.exists():
            logger.debug("Project urls.py doesn't exist")

            if self.is_in_project():
                stderr(f" · Could not find {urls_path}. Add this to `urlpatterns` manually: {url}")

            return

        transformer = Transformation(root_path=self.folder)

        try:
            # Append first because it fails, without changing the file, when `urlpatterns` isn't a plain list
            transformer.modify_file(
                path=urls_path, operation=AppendToList(name="urlpatterns", value=url)
            )
        except ValueError:
            stderr(f" · Could not update {urls_path}. Add this to `urlpatterns` manually: {url}")
            return

        transformer.modify_file(path=urls_path, operation=AddImport("django.urls", "path"))
        transformer.modify_file(path=urls_path, operation=url_import)

        stdout(
            f" · [cyan]{self.app_name}[/cyan] URLs added to [blue][link file://{urls_path}]{urls_path.name}[/blue]"
        )

    def add_static_folder_to_settings(self) -> None:
        """Add the project-level static folder to `STATICFILES_DIRS`."""

        settings_path = self.get_configuration_path("settings.py")

        value = '[BASE_DIR / "static"]'

        if not settings_path.exists():
            if self.is_in_project():
                stderr(
                    f" · Could not find {settings_path}. "
                    f"Check that `STATICFILES_DIRS` includes the new static/ folder, e.g. {value}"
                )

            return

        content = settings_path.read_text()

        # Don't guess when static files are already customized, e.g. `STATIC_ROOT` might be the same folder
        is_customized = "STATICFILES_DIRS" in content or "STATIC_ROOT" in content

        if not is_customized and "BASE_DIR = " in content:
            operation = AddVariable("STATICFILES_DIRS", value, after="STATIC_URL")

            try:
                Transformation(root_path=self.folder).modify_file(
                    path=settings_path, operation=operation
                )
                return
            except ValueError:
                logger.debug("STATIC_URL is not in the settings file")

        stderr(
            f" · Check that `STATICFILES_DIRS` in {settings_path} includes the new static/ folder, e.g. {value}"
        )

    def add_app_to_installed_apps(self, name: str, apps_path: Path, settings_path: Path):
        logger.debug(f"Add {name} to INSTALLED_APPS")

        if apps_path.exists():
            app_config_name = get_class_name(path=apps_path, base_class_name="AppConfig")

            if app_config_name:
                fully_qualified_app_config_name = f"{name}.apps.{app_config_name}"

                transformer = Transformation(root_path=self.folder)
                operation = AppendToList(
                    name="INSTALLED_APPS", value=f'"{fully_qualified_app_config_name}"'
                )

                try:
                    transformer.modify_file(path=settings_path, operation=operation)
                except ValueError:
                    stderr(
                        f" · Could not update {settings_path}. "
                        f'Add this to `INSTALLED_APPS` manually: "{fully_qualified_app_config_name}"'
                    )
                    return

                stdout(
                    f" · [cyan]{fully_qualified_app_config_name}[/cyan] added to [cyan]INSTALLED_APPS[/cyan] "
                    f"in [blue][link file://{settings_path}]{settings_path.name}[/blue]"
                )
            else:
                logger.error("app_config_name could not be determined")
        else:
            logger.error("apps.py doesn't exist")


class ApiAppCreator(AppCreator):
    default_app_name = "api"

    def create(self) -> None:
        super().create()

        self.create_index_view(resource_path="templates/api_template")
        self.add_urls_to_project()
        self.create_index_test(
            resource_path="templates/api_template",
            url="/" if self.is_minimal else f"/{self.app_name}/",
        )

        if self.is_new_project:
            self.redirect_root_to_index()

    def redirect_root_to_index(self) -> None:
        """Redirect `/` to the API, because otherwise it would be a 404 in a new project."""

        urls_path = self.get_configuration_path("urls.py")
        url = f'path("", RedirectView.as_view(pattern_name="{self.app_name}:index"))'
        transformation = Transformation(root_path=self.folder)

        for operation in (
            AppendToList(name="urlpatterns", value=url),
            AddImport("django.views.generic", "RedirectView"),
        ):
            transformation.modify_file(path=urls_path, operation=operation)


class DataAppCreator(AppCreator):
    default_app_name = "data"

    def create(self) -> None:
        super().create()

        # Remove default views.py
        (self.folder / self.app_name / "views.py").unlink(missing_ok=True)


class WebAppCreator(AppCreator):
    default_app_name = "web"

    def create(self) -> None:
        super().create()

        # Create project-level folder for static files
        static_path = self.project_folder / "static"

        if not static_path.exists():
            for name in ("css", "js", "img"):
                (static_path / name).mkdir(parents=True, exist_ok=True)
                # Keep the empty folder in git, so that `STATICFILES_DIRS` is valid in a fresh clone
                (static_path / name / ".gitkeep").touch()

            self.add_static_folder_to_settings()

        self.create_index_view(resource_path="templates/app_template")

        # The website in a new project is served from the root
        self.add_urls_to_project(prefix="" if self.is_new_project else None)
        self.create_index_test(resource_path="templates/app_template", url="/")

        # Create folder for templates
        (self.folder / self.app_name / "templates" / self.app_name).mkdir(
            parents=True, exist_ok=True
        )
        urls_template_file = TemplateFile(
            self.folder / self.app_name / "templates" / self.app_name / "index.html",
            {"app_name": self.app_name},
        )
        create_file(template_file=urls_template_file, resource_path="templates/app_template")

        # Create folder for templatetags
        (self.folder / self.app_name / "templatetags").mkdir(parents=True, exist_ok=True)
        (self.folder / self.app_name / "templatetags" / "__init__.py").touch(exist_ok=True)


class WorkerAppCreator(AppCreator):
    default_app_name = "worker"

    def create(self) -> None:
        super().create()

        if self.django_version and project_can_use_django((6, 0), self.django_version):
            # Create tasks.py with an example that uses `django.tasks`, which was added in Django 6.0
            resource_path = "templates/worker_template"
        else:
            # Create an empty tasks.py
            resource_path = "templates"

        create_file(
            template_file=TemplateFile(path=self.folder / self.app_name / "tasks.py"),
            resource_path=resource_path,
        )

        # Remove default views.py
        (self.folder / self.app_name / "views.py").unlink(missing_ok=True)
