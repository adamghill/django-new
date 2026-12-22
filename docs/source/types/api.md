# API

Create a Django API application.

## Quick Start

```bash
uvx django-new --api
```

## What's Included

### CORS Support

Pre-configured CORS headers for cross-origin requests:

```python
INSTALLED_APPS = [
    ...
    'corsheaders',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    ...
]

CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:8080",
]
```

## Project Structure

```
myapi/
├── manage.py
├── myapi/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── api/
│   ├── __init__.py
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   └── permissions.py
├── tests/
├── pyproject.toml
├── README.md
└── .gitignore
```

## Creating an API

...