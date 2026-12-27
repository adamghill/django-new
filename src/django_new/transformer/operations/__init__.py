from abc import ABC, abstractmethod
from pathlib import Path


class Operation(ABC):
    """Base class for all operations"""

    @abstractmethod
    def description(self) -> str:
        """Human-readable description of the operation"""

    @abstractmethod
    def can_handle(self, path: Path) -> bool:
        """Check if this operation can handle the given file"""

    @abstractmethod
    def apply(self, content: str) -> str:
        """Apply the operation to the given content"""

    @abstractmethod
    def format(self, content: str) -> str:
        """Format the given content"""
