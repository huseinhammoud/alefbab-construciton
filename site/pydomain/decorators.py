import functools
from typing import Any, Callable

from pydomain.base.base_query import BaseQuery

from .base.base_command import BaseCommand


def as_command(method):
    """
    Decorator that adapts PyDocument (from Rust) to BaseCommand.

    Rust sends: handler.save(py_doc)
    Python receives: save(self, command: BaseCommand)
    """

    @functools.wraps(method)
    def wrapper(self, py_doc: Any, *args, **kwargs):
        # Convert PyDocument to BaseCommand
        command = BaseCommand(py_doc)
        return method(self, command, *args, **kwargs)

    return wrapper


def as_query(method):
    """
    Decorator that adapts PyQuery (from Rust) to BaseQuery.

    Rust sends: handler.search(py_query)
    Python receives: search(self, query: BaseQuery)
    """

    @functools.wraps(method)
    def wrapper(self, py_query: Any, *args, **kwargs):
        # Convert
        query = BaseQuery(py_query)
        return method(self, query, *args, **kwargs)

    return wrapper


def public_only(handler_method: Callable) -> Callable:
    """Decorator to restrict command handlers to public users only."""

    @functools.wraps(handler_method)
    def wrapper(self, command: BaseCommand, context: Any) -> Any:
        if context.user_id != "public_user":
            raise ValueError("Only public users can execute this command.")
        return handler_method(self, command, context)

    return wrapper
