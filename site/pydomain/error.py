from typing import Any, Dict, Optional


class ValidationError(Exception):
    """Generic validation error with context."""

    def __init__(
        self,
        message: str,
        code: str,
        field: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message)
        self.code = code
        self.field = field
        self.context = context or {}
