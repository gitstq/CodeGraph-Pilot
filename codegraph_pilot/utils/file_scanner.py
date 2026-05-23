"""File system scanner for CodeGraph-Pilot."""

import fnmatch
import logging
import os
from typing import Dict, List, Optional, Set

logger = logging.getLogger(__name__)

# Language to file extension mapping
LANGUAGE_EXTENSIONS: Dict[str, Set[str]] = {
    "python": {".py", ".pyw", ".pyi"},
    "javascript": {".js", ".mjs", ".cjs"},
    "typescript": {".ts", ".tsx", ".mts", ".cts"},
    "go": {".go"},
    "java": {".java"},
    "rust": {".rs"},
    "c": {".c", ".h"},
    "cpp": {".cpp", ".cc", ".cxx", ".hpp", ".hxx", ".h"},
}

# Extension to language mapping (reverse lookup)
EXTENSION_LANGUAGE: Dict[str, str] = {}
for lang, exts in LANGUAGE_EXTENSIONS.items():
    for ext in exts:
        EXTENSION_LANGUAGE[ext] = lang


class FileScanner:
    """Scans file systems for source code files.

    Supports recursive directory traversal with extension filtering,
    depth limiting, .gitignore support, and language filtering.
    """

    DEFAULT_EXCLUDE_PATTERNS = [
        ".git", ".svn", ".hg", "__pycache__", "node_modules",
        "venv", ".venv", "env", ".env", "dist", "build",
        ".tox", ".mypy_cache", ".pytest_cache", ".idea",
        ".vscode", "target", "vendor", "third_party",
        "*.egg-info", ".eggs",
    ]

    def __init__(
        self,
        exclude_patterns: Optional[List[str]] = None,
        max_depth: int = -1,
        languages: Optional[List[str]] = None,
    ) -> None:
        """Initialize the file scanner.

        Args:
            exclude_patterns: Directory/file patterns to exclude.
            max_depth: Maximum scan depth (-1 for unlimited).
            languages: Languages to include (None for all).
        """
        self.exclude_patterns = list(self.DEFAULT_EXCLUDE_PATTERNS)
        if exclude_patterns:
            self.exclude_patterns.extend(exclude_patterns)
        self.max_depth = max_depth
        self.languages = set(languages) if languages else None

        # Load .gitignore patterns if present
        self._gitignore_patterns: List[str] = []

    def scan(self, root_path: str) -> List[str]:
        """Scan a directory for source code files.

        Args:
            root_path: The root directory to scan.

        Returns:
            A list of absolute file paths.
        """
        root_path = os.path.abspath(root_path)
        if not os.path.isdir(root_path):
            logger.error("Scan path is not a directory: %s", root_path)
            return []

        # Load .gitignore
        gitignore_path = os.path.join(root_path, ".gitignore")
        if os.path.exists(gitignore_path):
            self._load_gitignore(gitignore_path)

        files: List[str] = []
        self._scan_recursive(root_path, root_path, 0, files)
        return sorted(files)

    def _scan_recursive(
        self,
        current_path: str,
        root_path: str,
        current_depth: int,
        files: List[str],
    ) -> None:
        """Recursively scan directories.

        Args:
            current_path: Current directory being scanned.
            root_path: The original root directory.
            current_depth: Current recursion depth.
            files: Accumulator list for found files.
        """
        if self.max_depth >= 0 and current_depth > self.max_depth:
            return

        try:
            entries = sorted(os.listdir(current_path))
        except PermissionError:
            logger.warning("Permission denied: %s", current_path)
            return

        for entry in entries:
            full_path = os.path.join(current_path, entry)

            if self._should_exclude(entry, full_path):
                continue

            if os.path.isdir(full_path):
                self._scan_recursive(full_path, root_path, current_depth + 1, files)
            elif os.path.isfile(full_path):
                language = self.detect_language(full_path)
                if language and (self.languages is None or language in self.languages):
                    files.append(full_path)

    def _should_exclude(self, name: str, full_path: str) -> bool:
        """Check if a path should be excluded from scanning.

        Args:
            name: The file or directory name.
            full_path: The full path.

        Returns:
            True if the path should be excluded.
        """
        for pattern in self.exclude_patterns:
            if fnmatch.fnmatch(name, pattern):
                return True

        for pattern in self._gitignore_patterns:
            if fnmatch.fnmatch(name, pattern):
                return True
            # Check relative path match
            rel_path = os.path.relpath(full_path)
            if fnmatch.fnmatch(rel_path, pattern):
                return True
            if fnmatch.fnmatch(rel_path, f"**/{pattern}"):
                return True

        return False

    def _load_gitignore(self, gitignore_path: str) -> None:
        """Load patterns from a .gitignore file.

        Args:
            gitignore_path: Path to the .gitignore file.
        """
        try:
            with open(gitignore_path, "r", encoding="utf-8", errors="replace") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#"):
                        self._gitignore_patterns.append(line)
            logger.debug("Loaded %d .gitignore patterns", len(self._gitignore_patterns))
        except IOError:
            pass

    @staticmethod
    def detect_language(file_path: str) -> Optional[str]:
        """Detect the programming language of a file based on its extension.

        Args:
            file_path: The file path.

        Returns:
            The language name, or None if not recognized.
        """
        _, ext = os.path.splitext(file_path)
        ext = ext.lower()
        return EXTENSION_LANGUAGE.get(ext)

    @staticmethod
    def get_supported_extensions() -> Set[str]:
        """Get all supported file extensions.

        Returns:
            A set of supported file extensions.
        """
        return set(EXTENSION_LANGUAGE.keys())

    @staticmethod
    def get_supported_languages() -> List[str]:
        """Get all supported language names.

        Returns:
            A list of supported language names.
        """
        return sorted(LANGUAGE_EXTENSIONS.keys())
