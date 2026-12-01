"""World loading shared by the tools.

standalone_modules() loads logic/document.py and the data package by path, so a tool
can read and validate the logic without importing Archipelago.
"""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent      # apworld root


def _module_from_path(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    return module


def package_from_path(name: str, path: Path):
    """A package loaded by path under `name`, registered so its relative imports resolve."""
    spec = importlib.util.spec_from_file_location(name, path / "__init__.py", submodule_search_locations=[str(path)])
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    return module


def standalone_data():
    """The data package loaded by path; it imports nothing from Archipelago."""
    return package_from_path("mmzxalc_data", ROOT / "data")


def standalone_modules():
    """(logic.document, data) loaded by path; neither imports anything from Archipelago."""
    return _module_from_path("mmzxalc_logic_document", ROOT / "logic" / "document.py"), standalone_data()
