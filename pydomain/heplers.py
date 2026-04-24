from __future__ import annotations

from typing import Optional
import os
import sys
import os


class ValidationError(Exception):
    """Exception raised when document validation fails."""

    def __init__(self, message: str, field: Optional[str] = None):
        super().__init__(message)
        self.message = message
        self.field = field


# Ensure project root (containing `egretpy`) is on sys.path for controller imports
try:
    _controllers_dir = os.path.dirname(os.path.abspath(__file__))
    _project_root = os.path.dirname(_controllers_dir)
    if _project_root not in sys.path:
        sys.path.insert(0, _project_root)

except Exception:
    pass


def _pascal_to_snake(name: str) -> str:
    """InvoiceItem -> invoice_item"""
    return "".join(["_" + c.lower() if c.isupper() else c for c in name]).lstrip("_")


def _snake_to_pascal(name: str) -> str:
    """invoice_item -> InvoiceItem"""
    return "".join(word.capitalize() for word in name.split("_"))
