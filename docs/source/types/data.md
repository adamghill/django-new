# Data-only

Create a Django application that has models, but no views or URLs. For example, to process data or to share models between applications.

```bash
uvx django-new --data [name] [folder]
```

## Application Structure

```text
.
├── config
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── data
│   ├── migrations
│   │   └── __init__.py
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   └── models.py
├── tests
│   ├── data
│   │   └── __init__.py
│   └── __init__.py
├── .env
├── .gitignore
├── manage.py
├── pyproject.toml
└── README.md
```

## What's Included

- `data/models.py` for your models
- `data/admin.py` to manage them in the Django admin, which is at `/admin/`
