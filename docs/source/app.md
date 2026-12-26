# Bare App

Create a Django application without a project.

```bash
uvx django-new --app [name] [folder]
```

```text
.
├── tests
│   └── {name}
│       └── __init__.py
└── {name}
    ├── migrations
    │   └── __init__.py
    ├── __init__.py
    ├── admin.py
    ├── apps.py
    ├── models.py
    └── views.py
```
