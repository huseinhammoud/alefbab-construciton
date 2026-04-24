from abc import ABC
from ..repository.repository import Repository


class BaseQueryService(ABC):
    """
    The Query Service Interface
    """

    def __init__(self, repository: Repository):
        self.repo = repository

    def log_info(self, message: str) -> None:
        """
        Log an info message (placeholder for actual logging integration).

        Args:
            message: The message to log
        """
        print(f"[INFO][BaseQueryService] {self.__class__.__name__}: {message}")
