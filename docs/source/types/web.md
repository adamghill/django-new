# Web

Create a Django application optimized for a traditional website with server-rendered templates.

```bash
uvx django-new --web [name] [folder]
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
├── static
│   ├── css
│   ├── img
│   └── js
├── tests
│   ├── web
│   │   └── __init__.py
│   └── __init__.py
├── web
│   ├── migrations
│   │   └── __init__.py
│   ├── templates
│   │   └── web
│   │       └── index.html
│   ├── templatetags
│   │   └── __init__.py
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── urls.py
│   └── views.py
├── .env
├── .gitignore
├── manage.py
├── pyproject.toml
└── README.md
```

## What's Included

- Example HTML template
- A test for the example page, which runs with `uv run pytest`
- Directory for static asset files, e.g. images, css, JavaScript
- Directory for [custom template tags](https://docs.djangoproject.com/en/stable/howto/custom-template-tags/) - small Python functions that can be used in templates

### Templates

Configuration for templates:

- Django template language
- Look for templates in apps
- Context processors
  - `request` - Web request
  - `auth` - User authentication
  - `messages` - Flash messages

### Middleware

Essential middleware for web applications:

- `SecurityMiddleware` - Security headers
- `SessionMiddleware` - Session support
- `CommonMiddleware` - Common HTTP features
- `CsrfViewMiddleware` - CSRF protection
- `AuthenticationMiddleware` - User authentication
- `MessageMiddleware` - Flash messages

### Installed Apps

Pre-installed Django apps:

- `django.contrib.admin` - Admin interface
- `django.contrib.auth` - Authentication
- `django.contrib.contenttypes` - Content types framework
- `django.contrib.sessions` - Session framework
- `django.contrib.messages` - Messaging framework
- `django.contrib.staticfiles` - Static file handling

## Project Structure

```
mywebsite/
├── manage.py
├── mywebsite/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── templates/
│   └── base.html
├── static/
│   ├── css/
│   ├── js/
│   └── images/
├── media/
├── tests/
├── pyproject.toml
├── README.md
└── .gitignore
```

## Common Patterns

### Creating Views

```python
from django.shortcuts import render

def home(request):
    return render(request, 'home.html', {
        'title': 'Welcome'
    })
```

### URL Configuration

```python
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
]
```

### Template Inheritance

**base.html:**
```html
<!DOCTYPE html>
<html>
<head>
    <title>{% block title %}My Site{% endblock %}</title>
</head>
<body>
    {% block content %}{% endblock %}
</body>
</html>
```

**home.html:**
```html
{% extends "base.html" %}

{% block title %}Home{% endblock %}

{% block content %}
    <h1>Welcome!</h1>
{% endblock %}
```

## Static Files

### Development

Static files are served automatically in development:

```python
# settings.py
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
```

### Production

Collect static files for production:

```bash
uv run python manage.py collectstatic
```
