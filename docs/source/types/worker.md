# Worker

Create Django projects optimized for background task processing.

## Quick Start

```bash
uvx django-new --worker
```

## What's Included

### Task Configuration

## Project Structure

```
myworker/
├── manage.py
├── myworker/
│   ├── __init__.py
│   ├── settings.py
│   ├── celery.py
│   ├── urls.py
│   └── wsgi.py
├── tasks/
│   ├── __init__.py
│   ├── tasks.py
│   └── schedules.py
├── tests/
├── pyproject.toml
├── README.md
└── .gitignore
```

## Creating Tasks

### Basic Task

```python
# tasks.py

```

## Running Tasks

### Call Tasks Asynchronously

```python
from tasks.tasks import send_email

# Call task asynchronously
result = send_email.delay('user@example.com', 'Hello', 'Message body')

# Get task ID
task_id = result.id

# Check if task is ready
if result.ready():
    print(result.get())
```
