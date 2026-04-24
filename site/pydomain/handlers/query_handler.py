from abc import ABC, abstractmethod
from typing import Any, Dict, Generic, TypeVar, final

from pydomain.base.base_query import BaseQuery
from pydomain.base.query_result import QueryResult
from pydomain.repository.repository import Repository
from pydomain.decorators import as_query

# Type variable for response type
# T = TypeVar("T", bound=BaseResponse)


class QueryHandler(ABC):
    def __init__(self, repo: Any):
        self.repo = Repository(repo)

    @abstractmethod
    @as_query
    def execute(self, query: BaseQuery, context: Any) -> QueryResult:
        """Execute the query and return a response."""
        pass

    @final
    def controller_execute(self, py_query: Any, context: Any) -> Dict[str, Any]:
        """Controller method to handle query execution from external calls."""
        query = BaseQuery(py_query)
        result: QueryResult = self.execute(query, context)  # enforce type
        return result.to_view(
            query.view_type(), query.get_column_description()
        )  # guaranteed

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        if "controller_execute" in cls.__dict__:
            raise TypeError(
                f"Cannot override final method 'controller_execute' in {cls.__name__}"
            )
