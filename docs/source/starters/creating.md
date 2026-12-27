# Creating a Starter

A starter is a folder with the files of a Django project. This is a small one:

```text
my-starter
├── config
│   ├── __init__.py
│   ├── settings.py
│   └── urls.py
├── manage.py
├── pyproject.toml
└── README.md
```

## Variables

Use Django template syntax for the parts that are different in each project. For example, in `pyproject.toml`:

```toml
[project]
name = "{{ project_name }}"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = [
    "Django>=5.2",
]
```

Variables are replaced in `.py` files, `pyproject.toml`, and `README.md`. All other files, like HTML templates, are copied without changes.

These variables come from Django's [`startproject`](https://docs.djangoproject.com/en/stable/ref/django-admin/#startproject) command:

- `{{ project_name }}` - Project name, e.g. `my_site`
- `{{ camel_case_project_name }}` - Project name in camel case, e.g. `MySite`
- `{{ project_directory }}` - Full path of the new project
- `{{ secret_key }}` - Generated secret key
- `{{ django_version }}` - Version of Django that `django-new` runs on, _not_ the value of `--django`
- `{{ docs_version }}` - Version of the Django documentation, e.g. `5.2`

Any other variable is left blank, and `django-new` shows a warning. Use the [`default`](https://docs.djangoproject.com/en/stable/ref/templates/builtins/#default) filter, e.g. `{{ author|default:"me" }}`, to set a value and avoid the warning.

To keep template syntax in a rendered file, e.g. an example in `README.md`, put it inside of `{% verbatim %}` and `{% endverbatim %}`. This is also needed for Python code that looks like template syntax, e.g. `{{0,3}}` in an f-string. Otherwise, `django-new` shows an error and doesn't create the project.

## File Names

- `project_name` in the name of a file or folder is replaced, e.g. `project_name/settings.py` becomes `my_site/settings.py`.
- Files that end with `.py-tpl` are renamed to `.py`. This is useful when a file with variables isn't valid Python.
- Folders that start with a `.`, like `.github`, are not copied. Files that start with a `.` are.

## Trying It Out

```bash
uvx django-new --starter=./my-starter my_site ./my_site
cd my_site
uv run python manage.py check
```

## Sharing It

Push the starter to a public GitHub repository:

```bash
uvx django-new --starter={user}/{repo} [name] [folder]
```

Everything in the repository is copied into the new project. To keep other files out, or to have several starters in one repository, put each starter in its own folder and use `--starter={user}/{repo}/{folder}`.

On other sites, use the URL of an archive. It should only have one starter.
