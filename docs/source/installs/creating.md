# Creating

## Custom Transformations

Create your own transformations to modify Django projects programmatically.

## Overview

Transformations are Python classes that modify files in a Django project. They use the transformer pattern to apply changes safely with rollback support.

## Quick Start

```python
from pathlib import Path
from django_new.transformer import Transformation
from django_new.transformer.operations.python import AppendToList

class AddMyAppTransformation(Transformation):
    def forwards(self):
        \"\"\"Apply the transformation.\"\"\"
        operation = AppendToList(
            name="INSTALLED_APPS",
            value='"myapp"'
        )
        self.modify_file(path="settings.py", operation=operation)
    
    def backwards(self):
        \"\"\"Reverse the transformation.\"\"\"
        pass
```

## Transformation Basics

### Base Class

All transformations inherit from `Transformation`:

```python
from django_new.transformer import Transformation

class MyTransformation(Transformation):
    def __init__(self, root_path: Path):
        super().__init__(root_path)
        # Custom initialization
    
    def forwards(self):
        \"\"\"Apply changes.\"\"\"
        raise NotImplementedError
    
    def backwards(self):
        \"\"\"Reverse changes.\"\"\"
        raise NotImplementedError
```

### Required Methods

#### forwards()

Applies the transformation:

```python
def forwards(self):
    # Add package to INSTALLED_APPS
    self.modify_file(
        path="settings.py",
        operation=AppendToList(name="INSTALLED_APPS", value='"rest_framework"')
    )
    
    # Add middleware
    self.modify_file(
        path="settings.py",
        operation=AppendToList(
            name="MIDDLEWARE",
            value='"corsheaders.middleware.CorsMiddleware"',
            position=0
        )
    )
```

#### backwards()

Reverses the transformation:

```python
def backwards(self):
    from django_new.transformer.operations.python import RemoveFromList
    
    # Remove from INSTALLED_APPS
    self.modify_file(
        path="settings.py",
        operation=RemoveFromList(
            list_name="INSTALLED_APPS",
            value='"rest_framework"'
        )
    )
```

## Available Operations

### Python Operations

#### AppendToList

Add items to Python lists:

```python
from django_new.transformer.operations.python import AppendToList

# Append to end
operation = AppendToList(name="INSTALLED_APPS", value='"myapp"')

# Insert at position
operation = AppendToList(name="MIDDLEWARE", value='"myapp.middleware"', position=0)

# Append to nested list
operation = AppendToList(name="Settings.DATABASES", value='\"sqlite\"')
```

#### RemoveFromList

Remove items from Python lists:

```python
from django_new.transformer.operations.python import RemoveFromList

operation = RemoveFromList(
    list_name="INSTALLED_APPS",
    value='"myapp"'
)
```

### TOML Operations

#### AddKeyValue

Add key-value pairs to TOML files:

```python
from django_new.transformer.operations.toml import AddKeyValue

# Add to root
operation = AddKeyValue(
    name="",  # Root level
    key="version",
    value="1.0.0"
)

# Add to section
operation = AddKeyValue(
    name="tool.pytest",
    key="testpaths",
    value='["tests"]'
)
```

#### AppendToList (TOML)

Add items to TOML arrays:

```python
from django_new.transformer.operations.toml import AppendToList

operation = AppendToList(
    table_name="project",
    list_key="dependencies",
    value='"django>=4.0"'
)
```

## Applying Transformations

### Using Runner

```python
from django_new.transformer import Runner

# Create runner
runner = Runner(path=project_path, dry_run=False)

# Apply transformation
transformation = MyTransformation(root_path=project_path)
runner.install(transformation)

# Reverse transformation
runner.uninstall(transformation)
```

### Dry Run Mode

Test transformations without modifying files:

```python
runner = Runner(path=project_path, dry_run=True)
operations = runner.install(transformation)

# Review operations
for op in operations:
    print(op.description())
```

## Advanced Examples

### Multi-File Transformation

Modify multiple files in one transformation:

```python
class SetupAPITransformation(Transformation):
    def forwards(self):
        # Add to INSTALLED_APPS
        self.modify_file(
            path="settings.py",
            operation=AppendToList(
                name="INSTALLED_APPS",
                value='"rest_framework"'
            )
        )
        
        # Add to requirements
        self.modify_file(
            path="pyproject.toml",
            operation=AppendToList(
                table_name="project",
                list_key="dependencies",
                value='"djangorestframework"'
            )
        )
```

### Conditional Transformation

Apply changes based on conditions:

```python
class ConditionalTransformation(Transformation):
    def __init__(self, root_path: Path, use_postgres: bool = False):
        super().__init__(root_path)
        self.use_postgres = use_postgres
    
    def forwards(self):
        if self.use_postgres:
            self.modify_file(
                path="pyproject.toml",
                operation=AppendToList(
                    table_name="project",
                    list_key="dependencies",
                    value='"psycopg2-binary"'
                )
            )
```

### Chained Transformations

Apply multiple transformations in sequence:

```python
from django_new.transformer import Runner

runner = Runner(path=project_path)

transformations = [
    AddDRFTransformation(project_path),
    AddCORSTransformation(project_path),
    AddAuthTransformation(project_path),
]

for transformation in transformations:
    runner.install(transformation)
```

## Error Handling

### Rollback on Error

Transformations automatically rollback on errors:

```python
class SafeTransformation(Transformation):
    def forwards(self):
        try:
            # This will rollback if it fails
            self.modify_file(
                path="settings.py",
                operation=AppendToList(name="INSTALLED_APPS", value='"myapp"')
            )
        except Exception as e:
            # Automatic rollback happens here
            raise
```

### Custom Error Handling

```python
class CustomErrorTransformation(Transformation):
    def forwards(self):
        try:
            self.modify_file(
                path="settings.py",
                operation=AppendToList(name="INSTALLED_APPS", value='"myapp"')
            )
        except FileNotFoundError:
            # Handle missing file
            logger.error("settings.py not found")
            raise
        except ValueError as e:
            # Handle invalid operation
            logger.error(f"Invalid operation: {e}")
            raise
```

## Creating Custom Operations

### Define Operation Class

```python
from pathlib import Path
from django_new.transformer.operations import Operation

class MyCustomOperation(Operation):
    def __init__(self, target: str, value: str):
        self.target = target
        self.value = value
    
    def description(self) -> str:
        return f"Add {self.value} to {self.target}"
    
    def can_handle(self, path: Path) -> bool:
        # Check if this operation can handle the file
        return path.suffix == '.py'
    
    def apply(self, content: str) -> str:
        # Modify and return the content
        return content + f"\\n{self.target} = '{self.value}'\\n"
```

### Use Custom Operation

```python
class MyTransformation(Transformation):
    def forwards(self):
        self.modify_file(
            path="settings.py",
            operation=MyCustomOperation(
                target="MY_SETTING",
                value="my_value"
            )
        )
```

## Testing Transformations

### Unit Tests

```python
import pytest
from pathlib import Path

def test_transformation(tmp_path):
    # Create test file
    settings = tmp_path / "settings.py"
    settings.write_text("INSTALLED_APPS = []")
    
    # Apply transformation
    transformation = MyTransformation(root_path=tmp_path)
    transformation.forwards()
    
    # Verify changes
    content = settings.read_text()
    assert '"myapp"' in content
```

### Integration Tests

```python
def test_full_transformation(tmp_path):
    # Create project structure
    (tmp_path / "settings.py").write_text("INSTALLED_APPS = []")
    (tmp_path / "pyproject.toml").write_text("[project]\\n")
    
    # Run transformation
    runner = Runner(path=tmp_path)
    transformation = SetupAPITransformation(root_path=tmp_path)
    runner.install(transformation)
    
    # Verify all changes
    assert '"rest_framework"' in (tmp_path / "settings.py").read_text()
    assert '"djangorestframework"' in (tmp_path / "pyproject.toml").read_text()
```

### Test Rollback

```python
def test_rollback(tmp_path):
    settings = tmp_path / "settings.py"
    original = "INSTALLED_APPS = []"
    settings.write_text(original)
    
    transformation = MyTransformation(root_path=tmp_path)
    
    # Simulate error during transformation
    with pytest.raises(Exception):
        transformation.forwards()
        raise Exception("Simulated error")
    
    # Verify rollback
    assert settings.read_text() == original
```

## Best Practices

### 1. Keep Transformations Focused

Each transformation should do one thing well:

```python
# Good: Focused transformation
class AddDRFTransformation(Transformation):
    def forwards(self):
        self.modify_file(
            path="settings.py",
            operation=AppendToList(name="INSTALLED_APPS", value='"rest_framework"')
        )

# Avoid: Doing too much
class SetupEverythingTransformation(Transformation):
    def forwards(self):
        # Too many unrelated changes
        pass
```

### 2. Make Transformations Idempotent

Transformations should be safe to run multiple times:

```python
def forwards(self):
    # Check if already applied
    settings_path = self.root_path / "settings.py"
    content = settings_path.read_text()
    
    if '"myapp"' not in content:
        self.modify_file(
            path="settings.py",
            operation=AppendToList(name="INSTALLED_APPS", value='"myapp"')
        )
```

### 3. Implement Backwards

Always implement the backwards method:

```python
def backwards(self):
    from django_new.transformer.operations.python import RemoveFromList
    
    self.modify_file(
        path="settings.py",
        operation=RemoveFromList(list_name="INSTALLED_APPS", value='"myapp"')
    )
```

### 4. Use Descriptive Names

```python
# Good
class AddRestFrameworkTransformation(Transformation):
    pass

# Avoid
class Transformation1(Transformation):
    pass
```

### 5. Document Your Transformations

```python
class AddCeleryTransformation(Transformation):
    \"\"\"Add Celery configuration to Django project.
    
    This transformation:
    - Adds celery to INSTALLED_APPS
    - Creates celery.py configuration
    - Updates __init__.py to load Celery
    \"\"\"
    
    def forwards(self):
        # Implementation
        pass
```

## Next Steps

- Create your first transformation
- Test with dry-run mode
- Contribute transformations to the community
- Build reusable transformation libraries
