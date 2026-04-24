# app/core/service_factory.py
from __future__ import annotations
import importlib
import inspect
from pathlib import Path
from typing import Type

from pydomain.base.base_domain_service import BaseDomainService
from pydomain.repository.repository import Repository
from pydomain.heplers import _snake_to_pascal


_APPS_ROOT = Path("apps")  # project root that contains every app


class ServiceFactory:
    def __init__(self, repository: Repository):
        self.repo = repository  # PyBaseDocumentEntity from bridge

    def provide_service_class(
        self,
        doctype: str,
        *,
        app_name: str | None = None,
        module_name: str | None = None,
    ) -> Type[BaseDomainService] | None:

        search_roots: list[Path] = []

        if app_name and module_name:
            # single exact place
            search_roots.append(
                _APPS_ROOT / app_name / module_name / "domain" / "services"
            )
        else:
            # scan every app/module
            for app_dir in _APPS_ROOT.iterdir():
                if not app_dir.is_dir():
                    continue
                for mod_dir in app_dir.iterdir():
                    if mod_dir.is_dir() and (mod_dir / "domain" / "services").is_dir():
                        search_roots.append(mod_dir / "domain" / "services")

        file_name = f"{doctype}.py"
        expected_names = {
            _snake_to_pascal(doctype),  # Invoice
            _snake_to_pascal(doctype) + "Service",  # InvoiceService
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
                if cls.__name__ in expected_names and issubclass(
                    cls, BaseDomainService
                ):
                    return cls
        return None

    def build(
        self,
        doctype: str,
        *,
        app_name: str | None = None,
        module_name: str | None = None,
    ) -> BaseDomainService:

        cls = self.provide_service_class(
            doctype, app_name=app_name, module_name=module_name
        )
        if cls is None:
            # raise ModuleNotFoundError(
            #     f"No service class found for doctype '{doctype}' "
            #     f"(apps/<app>/<module>/domain/services/{doctype}.py)."
            # )
            return None
        return cls(self.repo)
