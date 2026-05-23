"""Go language regex-based parser for CodeGraph-Pilot."""

import logging
import re
from typing import Dict, List

from codegraph_pilot.parser.base import BaseParser, ParseResult

logger = logging.getLogger(__name__)


class GoParser(BaseParser):
    """Parser for Go source files using regex.

    Extracts functions, structs/interfaces, imports, function calls, and
    package-level variables from Go source code.
    """

    RE_PACKAGE = re.compile(r"^package\s+(\w+)", re.MULTILINE)
    RE_IMPORT = re.compile(r'import\s+(?:\(\s*(.*?)\s*\)|"([^"]+)")', re.DOTALL)
    RE_IMPORT_ALIAS = re.compile(r'(?:(\w+)\s+)?"([^"]+)"')
    RE_FUNC = re.compile(
        r"func\s+(?:\(([^)]+)\)\s+)?(\w+)\s*\(([^)]*)\)",
        re.MULTILINE,
    )
    RE_STRUCT = re.compile(
        r"type\s+(\w+)\s+struct\s*\{",
        re.MULTILINE,
    )
    RE_INTERFACE = re.compile(
        r"type\s+(\w+)\s+interface\s*\{",
        re.MULTILINE,
    )
    RE_METHOD = re.compile(
        r"func\s+\(([^)]+)\)\s*(\w+)\s*\(([^)]*)\)",
        re.MULTILINE,
    )
    RE_VAR = re.compile(
        r"^var\s+(\w+)", re.MULTILINE,
    )
    RE_CONST = re.compile(
        r"^const\s+(\w+)", re.MULTILINE,
    )
    RE_CALL = re.compile(
        r"(\w+(?:\.\w+)*)\s*\(",
        re.MULTILINE,
    )
    RE_TYPE_DECL = re.compile(
        r"type\s+(\w+)\s+", re.MULTILINE,
    )

    def parse(self) -> ParseResult:
        """Parse a Go source file using regex.

        Returns:
            A ParseResult containing extracted functions, structs, imports,
            calls, and variables.
        """
        result = ParseResult(
            file_path=self.file_path,
            language=self.language,
        )

        source = self._read_source()
        clean_source = self._strip_comments(source)

        # Parse package name
        pkg_match = self.RE_PACKAGE.search(clean_source)
        package_name = pkg_match.group(1) if pkg_match else "main"

        # Parse imports
        self._parse_imports(clean_source, result)

        # Parse structs and interfaces
        self._parse_types(clean_source, result)

        # Parse functions and methods
        self._parse_functions(clean_source, result)

        # Parse variables
        self._parse_variables(clean_source, result)

        # Parse function calls
        self._parse_calls(clean_source, result)

        return result

    def _strip_comments(self, source: str) -> str:
        """Remove Go comments from source.

        Args:
            source: The source code string.

        Returns:
            Source code with comments removed.
        """
        result = re.sub(r"//.*$", "", source, flags=re.MULTILINE)
        result = re.sub(r"/\*.*?\*/", "", result, flags=re.DOTALL)
        return result

    def _parse_imports(self, source: str, result: ParseResult) -> None:
        """Parse Go import statements.

        Args:
            source: The cleaned source code.
            result: The ParseResult to populate.
        """
        # Multi-line imports
        for match in self.RE_IMPORT.finditer(source):
            multi = match.group(1)
            single = match.group(2)

            if multi:
                for imp_match in self.RE_IMPORT_ALIAS.finditer(multi):
                    alias = imp_match.group(1)
                    module = imp_match.group(2)
                    result.imports.append({
                        "name": module,
                        "alias": alias if alias != "_" else None,
                        "line": source[:match.start()].count("\n") + 1,
                    })
            elif single:
                result.imports.append({
                    "name": single,
                    "alias": None,
                    "line": source[:match.start()].count("\n") + 1,
                })

    def _parse_types(self, source: str, result: ParseResult) -> None:
        """Parse Go struct and interface definitions.

        Args:
            source: The cleaned source code.
            result: The ParseResult to populate.
        """
        for match in self.RE_STRUCT.finditer(source):
            name = match.group(1)
            line = source[:match.start()].count("\n") + 1
            members = self._extract_struct_members(source[match.end():])
            result.classes.append({
                "name": name,
                "line": line,
                "line_end": self._find_brace_end(source, match.end()),
                "bases": [],
                "members": members,
                "kind": "struct",
            })

        for match in self.RE_INTERFACE.finditer(source):
            name = match.group(1)
            line = source[:match.start()].count("\n") + 1
            members = self._extract_interface_members(source[match.end():])
            result.classes.append({
                "name": name,
                "line": line,
                "line_end": self._find_brace_end(source, match.end()),
                "bases": [],
                "members": members,
                "kind": "interface",
            })

    def _extract_struct_members(self, body: str) -> List[str]:
        """Extract field names from a struct body.

        Args:
            body: The struct body source code.

        Returns:
            A list of field names.
        """
        members: List[str] = []
        field_pattern = re.compile(r"(\w+)\s+(?:\w+(?:\.\w+)?)")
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

        for m in field_pattern.finditer(text):
            name = m.group(1)
            # Skip Go keywords
            if name not in ("type", "func", "var", "const", "import", "package", "return"):
                members.append(name)
        return members

    def _extract_interface_members(self, body: str) -> List[str]:
        """Extract method names from an interface body.

        Args:
            body: The interface body source code.

        Returns:
            A list of method names.
        """
        members: List[str] = []
        method_pattern = re.compile(r"(\w+)\s*\(")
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

        for m in method_pattern.finditer(text):
            name = m.group(1)
            if name not in ("func", "type", "var", "return", "if", "for"):
                members.append(name)
        return members

    def _parse_functions(self, source: str, result: ParseResult) -> None:
        """Parse Go function and method definitions.

        Args:
            source: The cleaned source code.
            result: The ParseResult to populate.
        """
        seen: set = set()

        # Regular functions (no receiver)
        for match in self.RE_FUNC.finditer(source):
            receiver = match.group(1)
            name = match.group(2)
            params_str = match.group(3)

            if receiver:
                # This is a method
                full_name = f"{receiver.strip()}.{name}"
            else:
                full_name = name

            if full_name in seen:
                continue
            seen.add(full_name)

            params = self._parse_go_params(params_str)
            line = source[:match.start()].count("\n") + 1
            result.functions.append({
                "name": full_name,
                "short_name": name,
                "line": line,
                "line_end": self._find_brace_end(source, source.find("{", match.end())),
                "parameters": params,
                "receiver": receiver.strip() if receiver else None,
            })

    def _parse_go_params(self, params_str: str) -> List[Dict]:
        """Parse Go function parameters.

        Args:
            params_str: The raw parameter string.

        Returns:
            A list of parameter dictionaries.
        """
        if not params_str.strip():
            return []
        params: List[Dict] = []
        # Go params can be: name type, or name1, name2 type
        parts = [p.strip() for p in params_str.split(",")]
        i = 0
        while i < len(parts):
            part = parts[i]
            if not part:
                i += 1
                continue
            tokens = part.split()
            if len(tokens) >= 2:
                params.append({"name": tokens[0], "default": None})
            elif len(tokens) == 1 and i + 1 < len(parts):
                # Could be grouped: a, b int
                next_tokens = parts[i + 1].split()
                if len(next_tokens) == 1 and next_tokens[0][0].islower():
                    params.append({"name": tokens[0], "default": None})
            i += 1
        return params

    def _parse_variables(self, source: str, result: ParseResult) -> None:
        """Parse Go package-level variables.

        Args:
            source: The cleaned source code.
            result: The ParseResult to populate.
        """
        for match in self.RE_VAR.finditer(source):
            name = match.group(1)
            line = source[:match.start()].count("\n") + 1
            result.variables.append({
                "name": name,
                "line": line,
                "line_end": line,
            })

        for match in self.RE_CONST.finditer(source):
            name = match.group(1)
            line = source[:match.start()].count("\n") + 1
            result.variables.append({
                "name": name,
                "line": line,
                "line_end": line,
                "is_const": True,
            })

    def _parse_calls(self, source: str, result: ParseResult) -> None:
        """Parse function call relationships.

        Args:
            source: The cleaned source code.
            result: The ParseResult to populate.
        """
        skip_names = {
            "if", "for", "range", "switch", "case", "default", "return",
            "go", "defer", "chan", "map", "func", "type", "var", "const",
            "import", "package", "struct", "interface", "make", "new",
            "len", "cap", "append", "copy", "delete", "close", "panic",
            "recover", "print", "println", "fmt", "true", "false", "nil",
            "string", "int", "int8", "int16", "int32", "int64",
            "uint", "uint8", "uint16", "uint32", "uint64",
            "float32", "float64", "complex64", "complex128",
            "byte", "rune", "bool", "error",
        }

        for match in self.RE_CALL.finditer(source):
            callee = match.group(1)
            base = callee.split(".")[0]
            if base in skip_names:
                continue
            line = source[:match.start()].count("\n") + 1

            caller = "<package>"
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
            start: Starting position (should be at or after opening brace).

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
