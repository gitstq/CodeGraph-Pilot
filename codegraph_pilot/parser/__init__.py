"""Parser package for CodeGraph-Pilot."""

from typing import Optional, Type

from codegraph_pilot.parser.base import BaseParser, ParseResult
from codegraph_pilot.parser.python_parser import PythonParser
from codegraph_pilot.parser.js_parser import JsParser
from codegraph_pilot.parser.go_parser import GoParser
from codegraph_pilot.parser.java_parser import JavaParser
from codegraph_pilot.parser.rust_parser import RustParser
from codegraph_pilot.parser.cpp_parser import CppParser

# Language name to parser class mapping
PARSER_REGISTRY: dict[str, Type[BaseParser]] = {
    "python": PythonParser,
    "javascript": JsParser,
    "typescript": JsParser,
    "go": GoParser,
    "java": JavaParser,
    "rust": RustParser,
    "c": CppParser,
    "cpp": CppParser,
}


def get_parser(language: str) -> Optional[Type[BaseParser]]:
    """Get the parser class for a given language.

    Args:
        language: The programming language name.

    Returns:
        The parser class, or None if no parser is available.
    """
    return PARSER_REGISTRY.get(language.lower())


__all__ = [
    "BaseParser",
    "ParseResult",
    "PythonParser",
    "JsParser",
    "GoParser",
    "JavaParser",
    "RustParser",
    "CppParser",
    "get_parser",
    "PARSER_REGISTRY",
]
