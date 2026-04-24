from __future__ import annotations

from datetime import date, datetime
from typing import Dict, Any, Optional
from abc import ABC
import re

from pydomain.heplers import ValidationError


class BaseDocument(ABC):

    def __init__(self, py_doc: Any):
        # Only run validation if this is the final class (not being overridden)
        expected = re.sub(r"(?<!^)(?=[A-Z])", "_", self.__class__.__name__).lower()
        if hasattr(py_doc, "get_doctype_name"):
            actual = py_doc.get_doctype_name()
        else:
            actual = None

        if actual != expected and expected != "base_document":
            raise ValueError(
                f"{self.__class__.__name__} requires doctype == '{expected}', got {actual!r}"
            )

        self._py = py_doc

    def as_dict(self) -> dict:
        if hasattr(self._py, "to_json"):
            return self._py.to_json()
        if hasattr(self._py, "to_dict"):
            return self._py.to_dict()
        return dict(self._py)

    def get(self, key, default=None):
        try:
            if hasattr(self._py, "get"):
                if key == "_old_document":
                    return self.get_latest_version()
                else:
                    return self._py.get(key, default)
            if hasattr(self._py, "get_field"):
                result = self._py.get_field(key)
                return result if result is not None else default
        except Exception:
            pass
        return default

    def _serialize_value(self, value):
        """Convert Python types to JSON-serializable formats."""
        if isinstance(value, (datetime, date)):
            return value.isoformat()
        return value

    def set(self, key, value):
        """Set a field value with proper serialization."""
        serialized = self._serialize_value(value)
        try:
            if hasattr(self._py, "set_field"):
                self._py.set_field(key, serialized)
            elif hasattr(self._py, "__setitem__"):
                self._py[key] = serialized
        except Exception as e:
            self.log_error(f"Failed to set {key}={value!r}: {e}")
            raise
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

    def set_name(self, name: str):
        self._py.set_name(name)

    def get_doctype(self):
        return self._py.get_doctype_name()

    def get_child_by_name(self, field_name: str, child_name: str):
        py_doc = self._py.get_child_by_name(field_name, child_name)
        return self._wrap(py_doc)

    def get_child_by_idx(self, field_name: str, child_idx: int):
        return self._wrap(self._py.get_child_by_idx(field_name, child_idx))

    def get_child_at_index(self, field_name: str, index: int):
        return self._wrap(self._py.get_child_by_local_idx(field_name, index))

    def remove_child_by_name(self, field_name: str, child_name: str):
        return self._wrap(self._py.remove_child_by_name(field_name, child_name))

    def remove_child_at_index(self, field_name: str, index: int):
        return self._wrap(self._py.remove_child_at_index(field_name, index))

    def add_child_to(self, field_name: str, doc: BaseDocument):
        self._py.add_child_document(field_name, doc._py)
        return True

    def log_error(self, message: str) -> None:
        """
        Log an error message (placeholder for actual logging integration).

        Args:
            message: The error message to log
        """
        print(f"[ERROR] {self.__class__.__name__}: {message}")

    def append(self, table_fieldname: str, row_data: Dict[str, Any]) -> None:
        """
        Append a row to a table field.

        Args:
            table_fieldname: The name of the table field
            row_data: The data for the new row
        """
        if table_fieldname not in self.doc:
            self.doc[table_fieldname] = []

        if not isinstance(self.doc[table_fieldname], list):
            raise ValueError(f"Field {table_fieldname} is not a table field")

        self.doc[table_fieldname].append(row_data)

    def remove_row(self, table_fieldname: str, index: int) -> None:
        """
        Remove a row from a table field by index.

        Args:
            table_fieldname: The name of the table field
            index: The index of the row to remove
        """
        if table_fieldname in self.doc and isinstance(self.doc[table_fieldname], list):
            if 0 <= index < len(self.doc[table_fieldname]):
                self.doc[table_fieldname].pop(index)

    def get_table_rows(self, table_fieldname: str) -> list:
        """
        Get all rows from a table field.

        Args:
            table_fieldname: The name of the table field

        Returns:
            List of rows, or empty list if field doesn't exist
        """
        return (
            self.doc.get(table_fieldname, [])
            if isinstance(self.doc.get(table_fieldname), list)
            else []
        )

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
        doc_name = self._py.name
        return f"{self.__class__.__name__}({doc_name})"

    def __repr__(self) -> str:
        """Detailed string representation of the controller."""
        return f"{self.__class__.__name__}(doc={self._py.name, self._py.get_doctype()})"
