from __future__ import annotations

from typing import Any, Optional
from abc import ABC

from pydomain.heplers import ValidationError


class BaseQuery(ABC):

    def __init__(self, py_query: Any):
        self._py = py_query

    def view_type(self) -> str:
        return self._py.view_type()

    def get_column_description(self) -> Any:
        return self._py.get_column_description()

    def get(self, key, default=None):
        try:
            if hasattr(self._py, "get"):
                return self._py.get(key, default)
            if hasattr(self._py, "get_param"):
                result = self._py.get_param(key)
                return result if result is not None else default
        except Exception:
            pass
        return default

    def set(self, key, value):
        try:
            if hasattr(self._py, "set_param"):
                self._py.set_param(key, value)
            elif hasattr(self._py, "__setitem__"):
                self._py[key] = value
        except Exception:
            pass
        return self

    def __getattr__(self, name):
        try:
            return self.get(name)
        except Exception as e:
            raise AttributeError(name) from e

    def __setattr__(self, name, value):
        if name.startswith("_"):
            return super().__setattr__(name, value)
        self.set(name, value)

    def log_error(self, message: str) -> None:
        """
        Log an error message (placeholder for actual logging integration).

        Args:
            message: The error message to log
        """
        print(f"[ERROR] {self.__class__.__name__}: {message}")

    def log_info(self, message: str) -> None:
        """
        Log an info message (placeholder for actual logging integration).

        Args:
            message: The message to log
        """
        print(f"[INFO] {self.__class__.__name__}: {message}")

    def throw(self, message: str, field: Optional[str] = None) -> None:
        """
        Raise a validation error.

        Args:
            message: The error message
            field: The field that caused the error (optional)
        """
        raise ValidationError(message, field)

    # Database Operations (using the injected CRUD service)

    def __str__(self) -> str:
        """String representation of the controller."""
        doc_name = self._py.get_query_name()
        return f"{self.__class__.__name__}({doc_name})"

    def __repr__(self) -> str:
        """Detailed string representation of the controller."""
        return f"{self.__class__.__name__}(query={self._py.get_query_name()})"
