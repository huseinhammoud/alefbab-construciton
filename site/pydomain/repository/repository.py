from typing import Any, List

from pydomain.factories.document_factory import DocumentFactory
from pydomain.base.base_document import BaseDocument


class Repository:
    def __init__(self, crud: Any):
        self.crud = crud  # PyBaseDocumentEntity from bridge

    def new_doc(self, doctype: str, data: dict | None = None) -> BaseDocument:

        py_doc = self.crud.create_document(doctype, data or {})
        Controller = DocumentFactory.provide_document_class(doctype)
        return Controller(py_doc)

    def new_document(self, doctype: str, data: dict | None = None) -> Any:

        py_doc = self.crud.create_document(doctype, data or {})
        return py_doc

    def save(self, document: BaseDocument):
        self.crud.save_document(document._py)

    def delete(self, document: BaseDocument):
        self.crud.delete_document(document._py)

    def update(self, document: BaseDocument):
        self.crud.update_document(document._py)

    def sql(self, query: str, values: Any) -> Any:

        result = self.crud.query("postgres", query, values)
        return result

    def list_docs(
        self, doctype: str, filters: List[List[str]] | None
    ) -> List[BaseDocument]:
        py_docs = self.crud.list_documents(doctype, filters)
        return [BaseDocument(py_doc) for py_doc in py_docs]

    def get_doc(self, doctype: str, name: str) -> BaseDocument:
        py_doc = self.crud.get_document(doctype, name)
        if py_doc is None:
            return None

        Controller = DocumentFactory.provide_document_class(doctype)
        return Controller(py_doc)

    def get_doctype(self, name: str) -> Any:
        return self.crud.get_doctype(name)

    def query(self, options: Any) -> Any:
        result = self.crud.query_documents(options)
        return result
