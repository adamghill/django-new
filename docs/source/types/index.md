# Overview

`django-new` supports multiple project types, each optimized with the files and folders for a specific use case.

```{toctree}
:maxdepth: 2
:hidden:

web
api
worker
data
minimal
```

## Use Cases

| Use Case | Command | Best For |
|----------|---------|----------|
| **Web Application** | `--web` | Traditional website with templates and static files |
| **API** | `--api` | RESTful APIs and microservices |
| **Worker** | `--worker` | Background tasks and job queues |
| **Data** | `--data` | Data processing and ETL |
| **Minimal** | `--minimal` | All application files in one folder (aka [DEP-15](https://github.com/django/deps/blob/main/accepted/0015-extended-startproject.rst)) |

## Choosing the Right Appication Type

The application structure is based on typical use cases.

### [Web Application](web.md)

- Server-rendered HTML templates
- Traditional Django views
- Form handling

### [API](api.md)

- RESTful API endpoints

### [Worker](worker.md)

- Background task processing
- Scheduled jobs
- Asynchronous operations
- Message queues
- Long-running tasks

### [Data](data.md)

- Data processing and ETL

### [Minimal](minimal.md)

- Prototypes and smaller applications
- Microservices
