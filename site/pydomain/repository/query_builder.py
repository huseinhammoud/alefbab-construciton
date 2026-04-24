from __future__ import annotations
from typing import List, Optional, Dict, Any, Union
import json


# ---------- low-level enums (mirrors Rust) ----------
class FilterOperator:
    EQUAL = "="
    NOT_EQUAL = "!="
    GREATER_THAN = ">"
    GREATER_THAN_OR_EQUAL = ">="
    LESS_THAN = "<"
    LESS_THAN_OR_EQUAL = "<="
    LIKE = "like"
    NOT_LIKE = "not like"
    IN = "in"
    NOT_IN = "not in"


# ---------- helper classes ----------
class FilterExpression:
    """A single condition: field, operator, value."""

    __slots__ = ("field_name", "operator", "value")

    def __init__(self, field_name: str, operator: FilterOperator, value: Any):
        self.field_name = field_name
        self.operator = operator
        self.value = value

    def to_json(self) -> Dict[str, Any]:
        return {
            "field_name": self.field_name,
            "operator": self.operator,
            "value": self.value,
        }


class FilterSet:
    """Collection of FilterExpression objects keyed by field name."""

    def __init__(self) -> None:
        self._data: Dict[str, FilterExpression] = {}

    def add(self, field: str, operator: FilterOperator, value: Any) -> FilterSet:
        self._data[field] = FilterExpression(field, operator, value)
        return self

    def is_empty(self) -> bool:
        return not self._data

    def __len__(self) -> int:
        return len(self._data)

    def to_dict(self) -> Dict[str, Any]:
        return {k: v.to_json() for k, v in self._data.items()}


# ---------- query-option builders ----------
class FilterOption:
    """Fluent builder for a single filter vector:  [doctype, field, op, value]."""

    def __init__(self, doctype: str) -> None:
        self._cond: List[str] = [doctype]

    # field selection
    def on(self, field: str) -> FilterOption:
        if len(self._cond) == 1:
            self._cond.append(field)
        else:
            self._cond[1] = field
        return self

    # operators
    def equal(self, value: str) -> List[str]:
        return self._op(FilterOperator.EQUAL, value)

    def not_equal(self, value: str) -> List[str]:
        return self._op(FilterOperator.NOT_EQUAL, value)

    def greater_than(self, value: str) -> List[str]:
        return self._op(FilterOperator.GREATER_THAN, value)

    def greater_than_or_equal(self, value: str) -> List[str]:
        return self._op(FilterOperator.GREATER_THAN_OR_EQUAL, value)

    def less_than(self, value: str) -> List[str]:
        return self._op(FilterOperator.LESS_THAN, value)

    def less_than_or_equal(self, value: str) -> List[str]:
        return self._op(FilterOperator.LESS_THAN_OR_EQUAL, value)

    def like(self, value: str) -> List[str]:
        return self._op(FilterOperator.LIKE, value)

    def not_like(self, value: str) -> List[str]:
        return self._op(FilterOperator.NOT_LIKE, value)

    def is_in(self, values: List[str]) -> List[str]:
        json_arr = json.dumps(values)
        return self._op(FilterOperator.IN, json_arr)

    def not_in(self, values: List[str]) -> List[str]:
        json_arr = json.dumps(values)
        return self._op(FilterOperator.NOT_IN, json_arr)

    def operator(self, op: str, value: str) -> List[str]:
        return self._op(op, value)

    # internal helper
    def _op(self, operator: Union[str, FilterOperator], value: str) -> List[str]:
        if len(self._cond) == 1:
            self._cond.append("")  # default field
        self._cond.append(str(operator))
        self._cond.append(value)
        return self._cond


class QueryOptions:
    """Builder for full query options."""

    def __init__(self, doctype: str) -> None:
        self.doctype: str = doctype
        self.fields: Optional[List[str]] = None
        self.filters: Optional[List[List[str]]] = None
        self.or_filters: Optional[List[List[str]]] = None
        self.sub_query_filters: Optional[List[List[str]]] = None
        self.or_sub_query_filters: Optional[List[List[str]]] = None
        self.order_by: Optional[str] = None
        self.start: Optional[int] = None
        self.page_length: Optional[int] = None

    # ---------- fields ----------
    def with_fields(self, fields: List[str]) -> QueryOptions:
        self.fields = fields
        return self

    def with_field(self, field: str) -> QueryOptions:
        if self.fields is None:
            self.fields = []
        self.fields.append(field)
        return self

    # ---------- filters ----------
    def filter_on(
        self,
        doctype: str,
        field: str,
        operator: Union[str, FilterOperator],
        value: str,
    ) -> QueryOptions:
        filt = [doctype, field, str(operator), value]
        if self.filters is None:
            self.filters = []
        self.filters.append(filt)
        return self

    def filter(
        self,
        field: str,
        operator: Union[str, FilterOperator],
        value: str,
    ) -> QueryOptions:
        return self.filter_on(self.doctype, field, operator, value)

    def add_filter(self, filt: List[str]) -> QueryOptions:
        if self.filters is None:
            self.filters = []
        self.filters.append(filt)
        return self

    def add_filters(self, filters: List[List[str]]) -> QueryOptions:
        if self.filters is None:
            self.filters = []
        self.filters.extend(filters)
        return self

    # ---------- or filters ----------
    def or_filter_on(
        self,
        doctype: str,
        field: str,
        operator: Union[str, FilterOperator],
        value: str,
    ) -> QueryOptions:
        filt = [doctype, field, str(operator), value]
        if self.or_filters is None:
            self.or_filters = []
        self.or_filters.append(filt)
        return self

    def or_filter(
        self,
        field: str,
        operator: Union[str, FilterOperator],
        value: str,
    ) -> QueryOptions:
        return self.or_filter_on(self.doctype, field, operator, value)

    def add_or_filter(self, filt: List[str]) -> QueryOptions:
        if self.or_filters is None:
            self.or_filters = []
        self.or_filters.append(filt)
        return self

    def add_or_filters(self, filters: List[List[str]]) -> QueryOptions:
        if self.or_filters is None:
            self.or_filters = []
        self.or_filters.extend(filters)
        return self

    # ---------- sub-query filters ----------
    def sub_query_filter_on(
        self,
        doctype: str,
        field: str,
        operator: Union[str, FilterOperator],
        value: str,
    ) -> QueryOptions:
        filt = [doctype, field, str(operator), value]
        if self.sub_query_filters is None:
            self.sub_query_filters = []
        self.sub_query_filters.append(filt)
        return self

    def sub_query_filter(
        self,
        field: str,
        operator: Union[str, FilterOperator],
        value: str,
    ) -> QueryOptions:
        return self.sub_query_filter_on(self.doctype, field, operator, value)

    def add_sub_query_filter(self, filt: List[str]) -> QueryOptions:
        if self.sub_query_filters is None:
            self.sub_query_filters = []
        self.sub_query_filters.append(filt)
        return self

    def add_sub_query_filters(self, filters: List[List[str]]) -> QueryOptions:
        if self.sub_query_filters is None:
            self.sub_query_filters = []
        self.sub_query_filters.extend(filters)
        return self

    # ---------- or sub-query filters ----------
    def or_sub_query_filter_on(
        self,
        doctype: str,
        field: str,
        operator: Union[str, FilterOperator],
        value: str,
    ) -> QueryOptions:
        filt = [doctype, field, str(operator), value]
        if self.or_sub_query_filters is None:
            self.or_sub_query_filters = []
        self.or_sub_query_filters.append(filt)
        return self

    def or_sub_query_filter(
        self,
        field: str,
        operator: Union[str, FilterOperator],
        value: str,
    ) -> QueryOptions:
        return self.or_sub_query_filter_on(self.doctype, field, operator, value)

    def add_or_sub_query_filter(self, filt: List[str]) -> QueryOptions:
        if self.or_sub_query_filters is None:
            self.or_sub_query_filters = []
        self.or_sub_query_filters.append(filt)
        return self

    def add_or_sub_query_filters(self, filters: List[List[str]]) -> QueryOptions:
        if self.or_sub_query_filters is None:
            self.or_sub_query_filters = []
        self.or_sub_query_filters.extend(filters)
        return self

    # ---------- ordering / pagination ----------
    def order_by(self, field: str, asc: bool = True) -> QueryOptions:
        direction = "asc" if asc else "desc"
        self.order_by = f"{field} {direction}"
        return self

    def paginate(self, start: int, page_length: int) -> QueryOptions:
        self.start = start
        self.page_length = page_length
        return self

    def limit(self, limit: int) -> QueryOptions:
        self.page_length = limit
        return self

    def offset(self, offset: int) -> QueryOptions:
        self.start = offset
        return self

    # ---------- final build ----------
    def build(self) -> Dict[str, Any]:
        """Return a plain dict ready for JSON serialisation."""
        d: Dict[str, Any] = {"doctype": self.doctype}
        if self.fields is not None:
            d["fields"] = self.fields
        if self.filters is not None:
            d["filters"] = self.filters
        if self.or_filters is not None:
            d["or_filters"] = self.or_filters
        if self.sub_query_filters is not None:
            d["sub_query_filters"] = self.sub_query_filters
        if self.or_sub_query_filters is not None:
            d["or_sub_query_filters"] = self.or_sub_query_filters
        if self.order_by is not None:
            d["order_by"] = self.order_by
        if self.start is not None:
            d["start"] = self.start
        if self.page_length is not None:
            d["page_length"] = self.page_length
        return d
