"""Java language regex-based parser for CodeGraph-Pilot."""

import logging
import re
from typing import Dict, List

from codegraph_pilot.parser.base import BaseParser, ParseResult

logger = logging.getLogger(__name__)


class JavaParser(BaseParser):
    """Parser for Java source files using regex.

    Extracts classes, interfaces, methods, imports, function calls, and
    class-level fields from Java source code.
    """

    RE_PACKAGE = re.compile(r"^package\s+([\w.]+)\s*;", re.MULTILINE)
    RE_IMPORT = re.compile(r"^import\s+(?:static\s+)?([\w.*]+)\s*;", re.MULTILINE)
    RE_CLASS = re.compile(
        r"(?:public|private|protected)?\s*(?:abstract|final|static)?\s*class\s+(\w+)(?:\s+extends\s+(\w+))?(?:\s+implements\s+([\w,\s]+))?\s*\{",
        re.MULTILINE,
    )
    RE_INTERFACE = re.compile(
        r"(?:public|private|protected)?\s*(?:abstract)?\s*interface\s+(\w+)(?:\s+extends\s+([\w,\s]+))?\s*\{",
        re.MULTILINE,
    )
    RE_ENUM = re.compile(
        r"(?:public|private|protected)?\s*enum\s+(\w+)(?:\s+implements\s+([\w,\s]+))?\s*\{",
        re.MULTILINE,
    )
    RE_METHOD = re.compile(
        r"(?:(?:public|private|protected)\s+)?(?:(?:static|final|abstract|synchronized|native)\s+)*"
        r"(?:<[^>]+>\s+)?"
        r"(\w+)\s+(\w+)\s*\(([^)]*)\)\s*(?:throws\s+[\w,\s]+)?\s*\{",
        re.MULTILINE,
    )
    RE_CONSTRUCTOR = re.compile(
        r"(?:(?:public|private|protected)\s+)?(\w+)\s*\(([^)]*)\)\s*(?:throws\s+[\w,\s]+)?\s*\{",
        re.MULTILINE,
    )
    RE_FIELD = re.compile(
        r"(?:(?:public|private|protected)\s+)?(?:(?:static|final|volatile|transient)\s+)*"
        r"(\w+(?:<[^>]+>)?)\s+(\w+)\s*[;=]",
        re.MULTILINE,
    )
    RE_CALL = re.compile(
        r"(\w+(?:\.\w+)*)\s*\(",
        re.MULTILINE,
    )
    RE_ANNOTATION = re.compile(r"@\w+(?:\([^)]*\))?", re.MULTILINE)

    def parse(self) -> ParseResult:
        """Parse a Java source file using regex.

        Returns:
            A ParseResult containing extracted classes, methods, imports,
            calls, and fields.
        """
        result = ParseResult(
            file_path=self.file_path,
            language=self.language,
        )

        source = self._read_source()
        clean_source = self._strip_comments(source)

        # Parse package
        pkg_match = self.RE_PACKAGE.search(clean_source)
        package = pkg_match.group(1) if pkg_match else ""

        # Parse imports
        self._parse_imports(clean_source, result)

        # Parse classes, interfaces, enums
        self._parse_types(clean_source, result)

        # Parse methods
        self._parse_methods(clean_source, result)

        # Parse fields
        self._parse_fields(clean_source, result)

        # Parse calls
        self._parse_calls(clean_source, result)

        return result

    def _strip_comments(self, source: str) -> str:
        """Remove Java comments from source.

        Args:
            source: The source code string.

        Returns:
            Source code with comments removed.
        """
        result = re.sub(r"//.*$", "", source, flags=re.MULTILINE)
        result = re.sub(r"/\*.*?\*/", "", result, flags=re.DOTALL)
        # Remove annotations for cleaner parsing
        result = self.RE_ANNOTATION.sub("", result)
        return result

    def _parse_imports(self, source: str, result: ParseResult) -> None:
        """Parse Java import statements.

        Args:
            source: The cleaned source code.
            result: The ParseResult to populate.
        """
        for match in self.RE_IMPORT.finditer(source):
            module = match.group(1)
            line = source[:match.start()].count("\n") + 1
            result.imports.append({
                "name": module,
                "alias": None,
                "line": line,
            })

    def _parse_types(self, source: str, result: ParseResult) -> None:
        """Parse Java class, interface, and enum definitions.

        Args:
            source: The cleaned source code.
            result: The ParseResult to populate.
        """
        for match in self.RE_CLASS.finditer(source):
            name = match.group(1)
            extends = match.group(2)
            implements = match.group(3)
            line = source[:match.start()].count("\n") + 1
            bases = []
            if extends:
                bases.append(extends.strip())
            if implements:
                bases.extend([i.strip() for i in implements.split(",") if i.strip()])
            members = self._extract_type_members(source[match.end():])
            result.classes.append({
                "name": name,
                "line": line,
                "line_end": self._find_brace_end(source, match.end()),
                "bases": bases,
                "members": members,
                "kind": "class",
            })

        for match in self.RE_INTERFACE.finditer(source):
            name = match.group(1)
            extends = match.group(2)
            line = source[:match.start()].count("\n") + 1
            bases = []
            if extends:
                bases.extend([e.strip() for e in extends.split(",") if e.strip()])
            members = self._extract_type_members(source[match.end():])
            result.classes.append({
                "name": name,
                "line": line,
                "line_end": self._find_brace_end(source, match.end()),
                "bases": bases,
                "members": members,
                "kind": "interface",
            })

        for match in self.RE_ENUM.finditer(source):
            name = match.group(1)
            line = source[:match.start()].count("\n") + 1
            members = self._extract_type_members(source[match.end():])
            result.classes.append({
                "name": name,
                "line": line,
                "line_end": self._find_brace_end(source, match.end()),
                "bases": [],
                "members": members,
                "kind": "enum",
            })

    def _extract_type_members(self, body: str) -> List[str]:
        """Extract member names from a type body.

        Args:
            body: The type body source code.

        Returns:
            A list of member names.
        """
        members: List[str] = []
        depth = 0
        text = ""
        for char in body:
            if char == "{":
                depth += 1
            elif char == "}":
                if depth == 0:
                    break
                depth -= 1
            text += char

        method_pattern = re.compile(r"(\w+)\s*\(")
        field_pattern = re.compile(r"(\w+(?:<[^>]+>)?)\s+(\w+)\s*[;=]")

        for m in method_pattern.finditer(text):
            name = m.group(1)
            if name not in ("if", "for", "while", "switch", "catch", "class", "new", "return", "else"):
                members.append(name)

        return members

    def _parse_methods(self, source: str, result: ParseResult) -> None:
        """Parse Java method definitions.

        Args:
            source: The cleaned source code.
            result: The ParseResult to populate.
        """
        seen: set = set()
        java_types = {
            "void", "int", "long", "short", "byte", "char", "boolean", "float", "double",
            "String", "Object", "Class", "List", "Map", "Set", "Integer", "Long",
            "Boolean", "Double", "Float", "Byte", "Short", "Character",
        }

        for match in self.RE_METHOD.finditer(source):
            return_type = match.group(1)
            name = match.group(2)
            params_str = match.group(3)

            if return_type in java_types or return_type[0].isupper() or return_type.endswith("[]"):
                full_name = name
                if full_name in seen:
                    continue
                seen.add(full_name)

                params = self._parse_java_params(params_str)
                line = source[:match.start()].count("\n") + 1
                result.functions.append({
                    "name": full_name,
                    "line": line,
                    "line_end": self._find_brace_end(source, match.end()),
                    "parameters": params,
                    "return_type": return_type,
                })

    def _parse_java_params(self, params_str: str) -> List[Dict]:
        """Parse Java method parameters.

        Args:
            params_str: The raw parameter string.

        Returns:
            A list of parameter dictionaries.
        """
        if not params_str.strip():
            return []
        params: List[Dict] = []
        for param in params_str.split(","):
            param = param.strip()
            if not param:
                continue
            tokens = param.split()
            if len(tokens) >= 2:
                name = tokens[-1]
                params.append({"name": name, "default": None})
        return params

    def _parse_fields(self, source: str, result: ParseResult) -> None:
        """Parse Java class-level fields.

        Args:
            source: The cleaned source code.
            result: The ParseResult to populate.
        """
        skip_types = {
            "if", "for", "while", "switch", "catch", "class", "new", "return",
            "else", "try", "finally", "throw", "throws", "case", "default",
            "public", "private", "protected", "static", "final", "abstract",
            "synchronized", "volatile", "transient", "native", "void",
            "int", "long", "short", "byte", "char", "boolean", "float", "double",
        }

        for match in self.RE_FIELD.finditer(source):
            type_name = match.group(1)
            field_name = match.group(2)
            if field_name in skip_types or type_name in skip_types:
                continue
            line = source[:match.start()].count("\n") + 1
            result.variables.append({
                "name": field_name,
                "line": line,
                "line_end": line,
                "type": type_name,
            })

    def _parse_calls(self, source: str, result: ParseResult) -> None:
        """Parse function call relationships.

        Args:
            source: The cleaned source code.
            result: The ParseResult to populate.
        """
        skip_names = {
            "if", "for", "while", "switch", "case", "default", "return",
            "new", "throw", "throws", "catch", "try", "finally", "else",
            "class", "interface", "enum", "extends", "implements",
            "import", "package", "public", "private", "protected",
            "static", "final", "abstract", "synchronized", "void",
            "int", "long", "short", "byte", "char", "boolean", "float", "double",
            "this", "super", "null", "true", "false",
            "String", "Integer", "Long", "Double", "Float", "Boolean",
            "System", "Math", "Arrays", "Collections", "Objects",
        }

        for match in self.RE_CALL.finditer(source):
            callee = match.group(1)
            base = callee.split(".")[0]
            if base in skip_names:
                continue
            line = source[:match.start()].count("\n") + 1

            caller = "<class>"
            for func in result.functions:
                if func["line"] <= line <= func.get("line_end", func["line"]):
                    caller = func["name"]
                    break

            result.calls.append({
                "caller": caller,
                "callee": callee,
                "line": line,
            })

    def _find_brace_end(self, source: str, start: int) -> int:
        """Find the line of the matching closing brace.

        Args:
            source: The full source code.
            start: Starting position.

        Returns:
            The line number of the closing brace.
        """
        if start < 0 or start >= len(source):
            return source.count("\n") + 1
        depth = 0
        pos = start
        while pos < len(source):
            if source[pos] == "{":
                depth += 1
            elif source[pos] == "}":
                depth -= 1
                if depth == 0:
                    return source[:pos].count("\n") + 1
            pos += 1
        return source.count("\n") + 1
