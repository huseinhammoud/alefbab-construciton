from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Union


# ---------- converters ----------
def _flat_to_obj(flat: Dict[str, List[Any]]) -> List[Dict[str, Any]]:
    keys, values = flat["keys"], flat["values"]
    return [dict(zip(keys, row)) for row in values]


def _obj_to_flat(obj: List[Dict[str, Any]]) -> Dict[str, List[Any]]:
    if not obj:
        return {"keys": [], "values": []}
    keys = list(obj[0].keys())
    values = [list(r.values()) for r in obj]
    return {"keys": keys, "values": values}


# ------------------------------------------------------------------
# QueryResult – stores **both** shapes; converts only once
# ------------------------------------------------------------------
@dataclass(slots=True)
class QueryResult:
    # exactly ONE of these two is filled at construction time
    _objects: Optional[List[Dict[str, Any]]] = None
    _flattened: Optional[Dict[str, List[Any]]] = None
    _raw: Optional[CompactQueryResponse] = None

    # optional pagination / meta
    page: int = 1
    size: Optional[int] = None
    extra_meta: Dict[str, Any] = field(default_factory=dict)

    # -------------------------------------------------------------- #
    # factory constructors – zero conversion
    # -------------------------------------------------------------- #
    @staticmethod
    def from_objects(
        rows: List[Dict[str, Any]],
        *,
        page: int = 1,
        size: Optional[int] = None,
        extra_meta: Optional[Dict[str, Any]] = None,
    ) -> QueryResult:
        return QueryResult(
            _objects=rows,
            page=page,
            size=size,
            extra_meta=extra_meta or {},
        )

    @staticmethod
    def from_flat(
        flat: Dict[str, List[Any]],
        *,
        page: int = 1,
        size: Optional[int] = None,
        extra_meta: Optional[Dict[str, Any]] = None,
    ) -> QueryResult:
        return QueryResult(
            _flattened=flat,
            page=page,
            size=size,
            extra_meta=extra_meta or {},
        )

    @staticmethod
    def from_raw_query_result(
        raw_result: CompactQueryResponse,
        *,
        page: int = 1,
        size: Optional[int] = None,
        extra_meta: Optional[Dict[str, Any]] = None,
    ) -> QueryResult:
        return QueryResult(
            _raw=raw_result,
            page=page,
            size=size,
            extra_meta=extra_meta or {},
        )

    # -------------------------------------------------------------- #
    # public façade – lazy conversion + cache
    # -------------------------------------------------------------- #
    def to_view(
        self,
        view_type: str,
        column_description: Any | None = None,
        *,
        is_paginated: bool = True,
    ) -> Dict[str, Any]:
        cols = column_description or self._auto_columns()
        slice_rows, meta = self._prepare_slice(view_type, cols, is_paginated)

        if view_type == "object":
            return {"_meta": meta, "data": slice_rows}
        if view_type == "flatten":
            return {"_meta": meta, "data": slice_rows}
        raise ValueError(f"Unknown view_type {view_type!r}")

    # ----------  internal helpers  ----------
    def _ensure_objects(self) -> List[Dict[str, Any]]:
        if self._objects is None:  # first time needed
            if self._raw is None:
                self._objects = _flat_to_obj(self._flattened)  # type: ignore[index]
            else:
                self._objects = self._raw.to_dicts()  # type: ignore[index]
        return self._objects

    def _ensure_flattened(self) -> Dict[str, List[Any]]:
        if self._flattened is None:  # first time needed
            if self._raw is None:
                self._flattened = _obj_to_flat(self._raw.to_dicts())  # type: ignore[index]
            else:
                self._flattened = _obj_to_flat(self._objects)  # type: ignore[index]
        return self._flattened

    def _auto_columns(self) -> List[Dict[str, Any]]:
        obj = self._ensure_objects()
        if not obj:
            return []
        return [{"fieldname": k, "label": k} for k in obj[0].keys()]

    def _prepare_slice(
        self,
        view_type: str,
        column_description: Any,
        is_paginated: bool,
    ) -> tuple[Union[List[Dict[str, Any]], Dict[str, List[Any]]], Dict[str, Any]]:
        total = len(self._ensure_objects())  # always count from objects

        if not is_paginated or self.size is None or self.size <= 0:
            meta = {
                "view_type": view_type,
                "page": 1,
                "size": None,
                "total": total,
                "pages": 1,
                "columns": column_description,
                **self.extra_meta,
            }
            return (
                self._ensure_flattened()
                if view_type == "flatten"
                else self._ensure_objects()
            ), meta

        # ---------- paginated ----------
        pages = (total + self.size - 1) // self.size
        start, end = (self.page - 1) * self.size, self.page * self.size
        meta = {
            "view_type": view_type,
            "page": self.page,
            "size": self.size,
            "total": total,
            "pages": pages,
            "columns": column_description,
            **self.extra_meta,
        }
        obj_slice = self._ensure_objects()[start:end]
        return (_obj_to_flat(obj_slice) if view_type == "flatten" else obj_slice), meta
