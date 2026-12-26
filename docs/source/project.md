# Bare Project

Create a Django project without an application.

```bash
uvx django-new --project [name] [folder]
```

```text
.
├── config
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── tests
│   └── __init__.py
├── .env
├── .gitignore
├── manage.py
├── pyproject.toml
└── README.md
```

Run `django-new` again with the same folder to add an application to it.
