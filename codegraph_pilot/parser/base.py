"""Base parser interface for CodeGraph-Pilot."""

import logging
import os
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


@dataclass
class ParseResult:
    """Result of parsing a source file.

    Attributes:
        file_path: Absolute path to the parsed file.
        language: Programming language of the file.
        functions: List of parsed functions/methods.
        classes: List of parsed classes/structs.
        imports: List of import statements.
        calls: List of function call relationships.
        variables: List of module-level variables.
        errors: List of parsing errors encountered.
    """

    file_path: str = ""
    language: str = ""
    functions: List[Dict] = field(default_factory=list)
    classes: List[Dict] = field(default_factory=list)
    imports: List[Dict] = field(default_factory=list)
    calls: List[Dict] = field(default_factory=list)
    variables: List[Dict] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)


class BaseParser(ABC):
    """Abstract base class for all language parsers.

    Subclasses must implement the parse() method to extract structural
    information from source code files.
    """

    def __init__(self, file_path: str, language: str) -> None:
        """Initialize the parser.

        Args:
            file_path: Absolute path to the source file.
            language: Programming language identifier.
        """
        self.file_path = os.path.abspath(file_path)
        self.language = language
        self._source: Optional[str] = None

    def _read_source(self) -> str:
        """Read the source file content.

        Returns:
            The source code as a string.

        Raises:
            FileNotFoundError: If the file does not exist.
            IOError: If the file cannot be read.
        """
        if self._source is None:
            with open(self.file_path, "r", encoding="utf-8", errors="replace") as f:
                self._source = f.read()
        return self._source

    @abstractmethod
    def parse(self) -> ParseResult:
        """Parse the source file and extract structural information.

        Returns:
            A ParseResult containing all extracted information.
        """
        ...

    def get_file_name(self) -> str:
        """Get the base name of the parsed file.

        Returns:
            The file name without directory path.
        """
        return os.path.basename(self.file_path)

    def get_relative_path(self, base_path: Optional[str] = None) -> str:
        """Get the relative path of the file from a base directory.

        Args:
            base_path: Base directory for relative path calculation.

        Returns:
            Relative file path string.
        """
        if base_path:
            return os.path.relpath(self.file_path, base_path)
        return self.file_path
