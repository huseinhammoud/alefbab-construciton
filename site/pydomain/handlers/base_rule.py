from abc import ABC, abstractmethod
from typing import Any, final

from pydomain.base.base_command import BaseCommand
from pydomain.repository.repository import Repository
from pydomain.decorators import as_command


class Rule(ABC):

    def __init__(self, repo: Any):
        self.repo = Repository(repo)

    @abstractmethod
    @as_command
    def evaluate(self, command: BaseCommand, context: Any, setting: Any) -> bool:
        pass

    @final
    def rule_evaluate(self, py_doc: Any, context: Any, setting: Any) -> bool:
        command = BaseCommand(py_doc)
        result = self.evaluate(command, context, setting)

        return result
