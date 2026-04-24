# app/core/document_factory.py
from __future__ import annotations

import importlib
import inspect
from pathlib import Path
from typing import Type, Any

from pydomain.base.base_command import BaseCommand
from pydomain.base.base_document import BaseDocument
from pydomain.heplers import _snake_to_pascal


_APPS_ROOT = Path("apps")  # project root that contains every app


class DocumentFactory:

    @staticmethod
    def provide_document_class(
        doctype: str,
        *,
        app_name: str | None = None,
        module_name: str | None = None,
    ) -> Type[BaseDocument]:
        """
        Locate the document class for <doctype> in
            apps/<app_name>/<module_name>/domain/entities/<doctype>.py
        Class may be named either <PascalDoctype> or <PascalDoctype>Entity.
        If app_name or module_name is omitted we scan **all** apps/modules
        and return the **first** match (handy for repl / tests).
        Returns None when nothing found – caller decides what to do.
        """
        search_roots: list[Path] = []

        if app_name and module_name:
            # single exact place
            search_roots.append(
                _APPS_ROOT / app_name / module_name / "domain" / "entities"
            )
        else:
            # scan every app/module
            for app_dir in _APPS_ROOT.iterdir():
                if not app_dir.is_dir():
                    continue
                for mod_dir in app_dir.iterdir():
                    if mod_dir.is_dir() and (mod_dir / "domain" / "entities").is_dir():
                        search_roots.append(mod_dir / "domain" / "entities")

        file_name = f"{doctype}.py"
        expected_names = {
            _snake_to_pascal(doctype),  # Invoice
            _snake_to_pascal(doctype) + "Entity",  # InvoiceEntity
        }

        for root in search_roots:
            candidate = root / file_name
            if not candidate.is_file():
                continue

            dotted = str(candidate.relative_to(_APPS_ROOT).with_suffix("")).replace(
                "/", "."
            )
            try:
                module = importlib.import_module(dotted)

            except Exception:  # broken file – keep looking
                continue

            for _, cls in inspect.getmembers(module, inspect.isclass):
                if cls.__name__ in expected_names and issubclass(cls, BaseDocument):
                    return cls
        return BaseDocument

    @staticmethod
    def build(
        doctype: str,
        py_doc: Any,
        *,
        app_name: str | None = None,
        module_name: str | None = None,
    ) -> BaseDocument:
        """
        Factory entry-point: return a concrete BaseDocument instance
        or raise a clear error when no document class is found.
        """
        cls = DocumentFactory.provide_document_class(
            doctype, app_name=app_name, module_name=module_name
        )
        print("cls: ", cls)
        if cls is None:
            raise ModuleNotFoundError(
                f"No document class found for doctype '{doctype}' "
                f"(apps/<app>/<module>/domain/entities/{doctype}.py)."
            )
        print("py_doc: ", py_doc)

        instance = cls(py_doc)
        print("instance: ", cls)

        return instance

    @staticmethod
    def from_command(command: BaseCommand) -> BaseDocument:
        """
        Factory entry-point: return a concrete BaseDocument instance
        or raise a clear error when no document class is found.
        """
        doctype = command.get_doctype()
        cls = DocumentFactory.provide_document_class(doctype)
        if cls is None:
            raise ModuleNotFoundError(
                f"No document class found for doctype '{doctype}' "
            )
        return cls(command.inner())
