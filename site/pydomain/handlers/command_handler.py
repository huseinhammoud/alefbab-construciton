from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Union, final

from pydomain.base.base_command import BaseCommand
from pydomain.repository.repository import Repository
from pydomain.decorators import as_command


@dataclass(frozen=True)
class EntityCreated:
    """Wrapper for entity creation results."""

    entity_id: str


class CommandHandler(ABC):

    Result = Union[None, EntityCreated]  # Valid return types

    def __init__(self, repo: Any):
        self.repo = Repository(repo)

    @abstractmethod
    @as_command
    def execute(self, command: BaseCommand, context: Any) -> Result:
        pass

    @final
    def controller_execute(self, py_doc: Any, context: Any) -> Result:
        command = BaseCommand(py_doc)
        result = self.execute(command, context)

        # Validate: if entity was created, ID must be present
        if isinstance(result, EntityCreated):
            if result.entity_id is None:
                raise ValueError("EntityCreated must contain a valid entity_id")
            else:
                return {"entity_id": result.entity_id}

        return result
