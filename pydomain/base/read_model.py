from enum import Enum
from dataclasses import dataclass
from typing import Generic, Optional, TypeVar, List

DataT = TypeVar("DataT")


class ReadModelKind(str, Enum):
    ITEM = "item"
    COLLECTION = "collection"
    SCALAR = "scalar"
    TABULAR = "tabular"
    # AGGREGATION = "aggregation"
    # TREE = "tree"
    # GRAPH = "graph"
    # TIME_SERIES = "time_series"


@dataclass(frozen=True)
class ReadModel(Generic[DataT]):
    kind: ReadModelKind
    data: DataT
    meta: Optional[dict] = None


@dataclass(frozen=True)
class ItemReadModel(ReadModel[DataT]):
    def __init__(self, data: DataT):
        super().__init__(kind=ReadModelKind.ITEM, data=data)


@dataclass(frozen=True)
class CollectionMeta:
    total: int
    limit: int
    offset: int


@dataclass(frozen=True)
class CollectionReadModel(ReadModel[List[DataT]]):
    def __init__(
        self,
        data: List[DataT],
        total: int,
        limit: int,
        offset: int,
    ):
        super().__init__(
            kind=ReadModelKind.COLLECTION,
            data=data,
            meta={
                "total": total,
                "limit": limit,
                "offset": offset,
            },
        )


ScalarT = TypeVar("ScalarT")


@dataclass(frozen=True)
class ScalarReadModel(ReadModel[ScalarT]):
    def __init__(self, value: ScalarT):
        super().__init__(kind=ReadModelKind.SCALAR, data=value)
