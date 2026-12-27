import re
from pathlib import Path

from django.core.management.base import CommandError
from django.core.management.commands.startproject import Command as StartProjectCommand
from django.core.management.utils import handle_extensions
from django.template import Context, Engine, TemplateSyntaxError
from django.template.base import Template, VariableNode

# Variables that `startproject` adds to its own options
STARTPROJECT_VARIABLES = (
    "camel_case_project_name",
    "django_version",
    "docs_version",
    "project_directory",
    "project_name",
    "secret_key",
)

# Characters that won't be in a starter, so that unknown variables can be found after rendering
MARKER = "\x00%s\x00"


class StarterCommand(StartProjectCommand):
    """Django's `startproject`, but keeps track of the unknown variables which it replaces with nothing"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # File and variable name
        self.unknown_variables: list[tuple[str, str]] = []

    def handle(self, **options):
        self.starter_options = dict(options)

        super().handle(**options)

    def handle_template(self, template, subdir):
        # The starter is a local folder after this, even when it is a URL or an archive
        starter_path = super().handle_template(template, subdir)
        self.unknown_variables = self.find_unknown_variables(Path(starter_path))

        return starter_path

    def find_unknown_variables(self, starter_path: Path) -> list[tuple[str, str]]:
        """Find unknown variables in the files that `startproject` will render.

        Raises a `CommandError` for files that can't be rendered, before anything is copied to the new project.
        """

        name = self.starter_options["name"]
        context = {**self.starter_options, **dict.fromkeys(STARTPROJECT_VARIABLES, name)}
        extensions = tuple(handle_extensions(self.starter_options["extensions"]))
        file_names = {
            name.strip() for names in self.starter_options["files"] for name in names.split(",")
        }
        unknown_variables = []
        errors = []

        for path in sorted(starter_path.rglob("*")):
            relative_path = path.relative_to(starter_path)

            # Folders that `startproject` skips
            if any(
                part.startswith(".") or part == "__pycache__" for part in relative_path.parts[:-1]
            ):
                continue

            new_path = str(relative_path).replace("project_name", name)

            for old_suffix, new_suffix in self.rewrite_template_suffixes:
                if new_path.endswith(old_suffix):
                    new_path = new_path.removesuffix(old_suffix) + new_suffix
                    break

            if path.is_file() and (new_path.endswith(extensions) or path.name in file_names):
                try:
                    unknown_variables.extend(
                        (new_path, variable) for variable in get_unknown_variables(path, context)
                    )
                except TemplateSyntaxError as e:
                    token = getattr(e, "token", None)
                    line = f", line {token.lineno}" if token else ""
                    # Some messages have several lines
                    message = " ".join(str(e).split())
                    errors.append(f"{relative_path}{line}: {message}")
                except UnicodeDecodeError:
                    errors.append(f"{relative_path}: not a UTF-8 file")

        if errors:
            raise CommandError(
                "Couldn't create the project, because these files in the starter can't be rendered as "
                "Django templates:\n" + "\n".join(f" · {error}" for error in errors)
            )

        return unknown_variables


def get_unknown_variables(path: Path, context: dict) -> list[str]:
    """Get the variables in a file that are not in the context, except for those with a default."""

    template = Engine(string_if_invalid=MARKER).from_string(path.read_text(encoding="utf-8"))
    content = template.render(Context(context, autoescape=False))

    # Rendering is what finds the variables, so that loops and `{% if %}` work, but it doesn't apply default values
    pattern = re.escape(MARKER).replace("%s", "([^\x00]+)")
    variables = dict.fromkeys(re.findall(pattern, content))

    return [
        variable for variable in variables if variable not in get_variables_with_default(template)
    ]


def get_variables_with_default(template: Template) -> set[str]:
    return {
        str(node.filter_expression.var)
        for node in template.nodelist.get_nodes_by_type(VariableNode)
        if isinstance(node, VariableNode)
        and any(
            getattr(func, "_filter_name", None) == "default"
            for func, _ in node.filter_expression.filters
        )
    }
