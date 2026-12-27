# API

Create a Django application that serves an API.

```bash
uvx django-new --api [name] [folder]
```

## Application Structure

```text
.
├── api
│   ├── migrations
│   │   └── __init__.py
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── urls.py
│   └── views.py
├── config
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── tests
│   ├── api
│   │   ├── __init__.py
│   │   └── test_views.py
│   └── __init__.py
├── .env
├── .gitignore
├── manage.py
├── pyproject.toml
└── README.md
```

## What's Included

- An example view that returns JSON at `/api/`
- A test for the example view, which runs with `uv run pytest`
- A temporary redirect from `/` to `/api/`, which can be replaced in `config/urls.py`

```python
from django.http import JsonResponse


def index(request):
    return JsonResponse({"message": "Hello from api!"})
```

When an API is added to an existing project, its URLs are under the name of the app, e.g. `/new_api/`, and there is no redirect.

With `--minimal`, the example view is at `/`.

## Next Steps

`django-new` does not choose an API framework. Plain Django views are enough for a small API, but a framework helps with validation, authentication, and interactive documentation. Popular options:

- [Django REST framework](https://www.django-rest-framework.org/tutorial/quickstart/), with [drf-spectacular](https://drf-spectacular.readthedocs.io/) for OpenAPI documentation
- [Django Ninja](https://django-ninja.dev/tutorial/), which includes OpenAPI documentation

Django's [community ecosystem](https://www.djangoproject.com/community/ecosystem/#api-development) page has more packages for APIs, authentication, background tasks, and other features.

## Calling the API from a browser

Browsers block JavaScript from reading a response from a different origin, unless the response has CORS headers that allow it. The scheme, domain, and port are all part of the origin, so a frontend at `http://localhost:5173` can't read an API at `http://localhost:8000`. Mobile apps, scripts, and other servers aren't affected.

Django doesn't have built-in support for CORS, but [django-cors-headers](https://github.com/adamchainz/django-cors-headers) adds the headers.

```bash
uv add django-cors-headers
```

Then, update `config/settings.py`:

```python
INSTALLED_APPS = [
    # ...
    "corsheaders",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",  # before the other middleware
    "django.middleware.security.SecurityMiddleware",
    # ...
]

# The origins of the frontend, without a path or a trailing slash
CORS_ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "https://www.example.com",
]

# Only add the headers to the API
CORS_URLS_REGEX = r"^/api/.*$"
```

Avoid `CORS_ALLOW_ALL_ORIGINS = True` unless the API is public, because it lets any website read the responses.

If the frontend logs in with Django's session cookie, it also needs:

- `CORS_ALLOW_CREDENTIALS = True`, and `credentials: "include"` in calls to `fetch`
- The frontend's origins in [`CSRF_TRUSTED_ORIGINS`](https://docs.djangoproject.com/en/stable/ref/settings/#csrf-trusted-origins), for requests that change data

CORS isn't needed when the frontend and the API have the same origin, for example when a proxy sends `/api/` to Django.
