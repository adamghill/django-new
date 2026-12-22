from rich.console import Group
from rich.live import Live
from rich.panel import Panel
from rich.spinner import Spinner
from rich.text import Text

import django_new.utils
from django_new.utils import console


class TaskPanel:
    def __init__(self, title: str = "Tasks"):
        self.title = title
        self.completed_tasks: list[str] = []
        self.current_task: str | None = None  # Currently in-progress task with spinner
        self.live: Live | None = None
        self.completed: bool = False

    def __enter__(self):
        self.live = Live(self._generate_renderable(), console=console, refresh_per_second=10)
        self.live.start()

        # Set this instance as the active global instance in utils
        django_new.utils.active_task_panel = self

        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        # Mark as completed and update one final time before stopping
        self.completed = True

        if self.live:
            self.live.update(self._generate_renderable())
            self.live.stop()

        django_new.utils.active_task_panel = None

    def update_status(self, message: str):
        """Update the current in-progress task message."""
        self.current_task = message

        if self.live:
            self.live.update(self._generate_renderable())

    def add_task(self, message: str):
        """Add a completed task (✅). This clears the current task spinner."""
        # Clear current task since we're completing something

        self.current_task = None
        self.completed_tasks.append(message)
        if self.live:
            self.live.update(self._generate_renderable())

    def _generate_renderable(self):
        renderables = []

        # Show completed tasks
        for task in self.completed_tasks:
            renderables.append(Text.from_markup(task))

        # Show current in-progress task with spinner
        if self.current_task and not self.completed:
            spinner = Spinner("dots", style="yellow")
            task_text = Text.from_markup(f" {self.current_task}")
            renderables.append(Group(spinner, task_text))

        return Panel(Group(*renderables), title=self.title, border_style="blue")
