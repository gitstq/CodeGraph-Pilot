"""JavaScript/TypeScript regex-based parser for CodeGraph-Pilot."""

import logging
import re
from typing import Dict, List, Optional

from codegraph_pilot.parser.base import BaseParser, ParseResult

logger = logging.getLogger(__name__)


class JsParser(BaseParser):
    """Parser for JavaScript and TypeScript source files using regex.

    Extracts functions, classes, imports/exports, function calls, and
    module-level variables from JS/TS source code.
    """

    # Regex patterns
    RE_FUNCTION = re.compile(
        r"(?:export\s+)?(?:async\s+)?function\s+(\w+)\s*\(([^)]*)\)",
        re.MULTILINE,
    )
    RE_ARROW_FUNCTION = re.compile(
        r"(?:export\s+)?(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s+)?\(([^)]*)\)\s*=>",
        re.MULTILINE,
    )
    RE_METHOD = re.compile(
        r"(?:async\s+)?(\w+)\s*\(([^)]*)\)\s*\{",
        re.MULTILINE,
    )
    RE_CLASS = re.compile(
        r"(?:export\s+)?(?:default\s+)?class\s+(\w+)(?:\s+extends\s+(\w+))?",
        re.MULTILINE,
    )
    RE_IMPORT = re.compile(
        r"import\s+(?:(?:\{([^}]*)\})|(\*\s+as\s+(\w+))|(\w+))\s+from\s+['\"]([^'\"]+)['\"]",
        re.MULTILINE,
    )
    RE_REQUIRE = re.compile(
        r"(?:const|let|var)\s+(\w+)\s*=\s*require\(['\"]([^'\"]+)['\"]\)",
        re.MULTILINE,
    )
    RE_CALL = re.compile(
        r"(\w+(?:\.\w+)*)\s*\(",
        re.MULTILINE,
    )
    RE_VARIABLE = re.compile(
        r"(?:export\s+)?(?:const|let|var)\s+(\w+)\s*=",
        re.MULTILINE,
    )
    RE_INTERFACE = re.compile(
        r"(?:export\s+)?interface\s+(\w+)(?:\s+extends\s+(\w+))?",
        re.MULTILINE,
    )
    RE_TYPE = re.compile(
        r"(?:export\s+)?type\s+(\w+)\s*=",
        re.MULTILINE,
    )

    def parse(self) -> ParseResult:
        """Parse a JavaScript/TypeScript source file using regex.

        Returns:
            A ParseResult containing extracted functions, classes, imports,
            calls, and variables.
        """
        result = ParseResult(
            file_path=self.file_path,
            language=self.language,
        )

        source = self._read_source()
        lines = source.split("\n")

        # Remove comments for cleaner parsing
        clean_source = self._strip_comments(source)

        # Parse imports
        self._parse_imports(clean_source, result)

        # Parse classes
        self._parse_classes(clean_source, result)

        # Parse functions
        self._parse_functions(clean_source, result)

        # Parse interfaces/types (TypeScript)
        if self.language == "typescript" or self.file_path.endswith(".ts") or self.file_path.endswith(".tsx"):
            self._parse_typescript(clean_source, result)

        # Parse variables
        self._parse_variables(clean_source, result)

        # Parse function calls
        self._parse_calls(clean_source, result)

        return result

    def _strip_comments(self, source: str) -> str:
        """Remove single-line and multi-line comments from source.

        Args:
            source: The source code string.

        Returns:
            Source code with comments removed.
        """
        # Remove single-line comments
        result = re.sub(r"//.*$", "", source, flags=re.MULTILINE)
        # Remove multi-line comments
        result = re.sub(r"/\*.*?\*/", "", result, flags=re.DOTALL)
        return result

    def _parse_imports(self, source: str, result: ParseResult) -> None:
        """Parse import statements from the source.

        Args:
            source: The cleaned source code.
            result: The ParseResult to populate.
        """
        for match in self.RE_IMPORT.finditer(source):
            named_imports = match.group(1)
            star_import = match.group(3)
            default_import = match.group(4)
            module_path = match.group(5)

            if named_imports:
                names = [n.strip() for n in named_imports.split(",") if n.strip()]
                for name in names:
                    alias = None
                    if " as " in name:
                        parts = name.split(" as ")
                        name = parts[0].strip()
                        alias = parts[1].strip()
                    result.imports.append({
                        "name": name,
                        "alias": alias,
                        "module": module_path,
                        "line": source[:match.start()].count("\n") + 1,
                    })
            elif star_import:
                result.imports.append({
                    "name": f"* as {star_import}",
                    "alias": star_import,
                    "module": module_path,
                    "line": source[:match.start()].count("\n") + 1,
                })
            elif default_import:
                result.imports.append({
                    "name": default_import,
                    "alias": None,
                    "module": module_path,
                    "line": source[:match.start()].count("\n") + 1,
                })

        # Parse require() calls
        for match in self.RE_REQUIRE.finditer(source):
            result.imports.append({
                "name": match.group(1),
                "alias": None,
                "module": match.group(2),
                "line": source[:match.start()].count("\n") + 1,
            })

    def _parse_classes(self, source: str, result: ParseResult) -> None:
        """Parse class definitions from the source.

        Args:
            source: The cleaned source code.
            result: The ParseResult to populate.
        """
        for match in self.RE_CLASS.finditer(source):
            class_name = match.group(1)
            base_class = match.group(2)
            line = source[:match.start()].count("\n") + 1

            # Find class body and extract members
            members = self._extract_class_members(source[match.end():])

            result.classes.append({
                "name": class_name,
                "line": line,
                "line_end": line + source[match.end():].split("}")[0].count("\n") if "}" in source[match.end():] else line,
                "bases": [base_class] if base_class else [],
                "members": members,
            })

    def _extract_class_members(self, class_body: str) -> List[str]:
        """Extract member names from a class body.

        Args:
            class_body: The class body source code.

        Returns:
            A list of member names.
        """
        members: List[str] = []
        # Match constructor, methods, and properties
        method_pattern = re.compile(r"(?:async\s+)?(\w+)\s*\(")
        prop_pattern = re.compile(r"(?:public|private|protected|readonly)?\s*(\w+)\s*(?:=|\:)")

        # Only look within the first closing brace
        depth = 0
        body = ""
        for char in class_body:
            if char == "{":
                depth += 1
            elif char == "}":
                if depth == 0:
                    break
                depth -= 1
            body += char

        for m in method_pattern.finditer(body):
            name = m.group(1)
            if name not in ("if", "for", "while", "switch", "catch", "function"):
                members.append(name)

        return members

    def _parse_functions(self, source: str, result: ParseResult) -> None:
        """Parse function definitions from the source.

        Args:
            source: The cleaned source code.
            result: The ParseResult to populate.
        """
        seen_names: set = set()

        # Regular functions
        for match in self.RE_FUNCTION.finditer(source):
            name = match.group(1)
            if name in seen_names:
                continue
            seen_names.add(name)
            params = self._parse_params(match.group(2))
            line = source[:match.start()].count("\n") + 1
            matched_text = match.group(0)
            result.functions.append({
                "name": name,
                "line": line,
                "line_end": self._find_block_end(source, match.end()),
                "parameters": params,
                "is_async": "async" in matched_text,
            })

        # Arrow functions
        for match in self.RE_ARROW_FUNCTION.finditer(source):
            name = match.group(1)
            if name in seen_names:
                continue
            seen_names.add(name)
            params = self._parse_params(match.group(2))
            line = source[:match.start()].count("\n") + 1
            matched_text = match.group(0)
            result.functions.append({
                "name": name,
                "line": line,
                "line_end": self._find_arrow_end(source, match.end()),
                "parameters": params,
                "is_async": "async" in matched_text,
            })

    def _parse_params(self, params_str: str) -> List[Dict]:
        """Parse a function parameter string.

        Args:
            params_str: The raw parameter string.

        Returns:
            A list of parameter dictionaries.
        """
        if not params_str.strip():
            return []
        params = []
        for param in params_str.split(","):
            param = param.strip()
            if not param:
                continue
            # Remove type annotations and default values
            name = param.split(":")[0].strip().split("=")[0].strip()
            # Remove destructuring markers
            name = name.lstrip("{").rstrip("}").strip()
            if name and name not in ("", "..."):
                params.append({"name": name, "default": None})
        return params

    def _find_block_end(self, source: str, start: int) -> int:
        """Find the end line of a code block starting at position.

        Args:
            source: The full source code.
            start: Starting position after the opening brace.

        Returns:
            The line number of the block end.
        """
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
        return source[:start].count("\n") + 1

    def _find_arrow_end(self, source: str, start: int) -> int:
        """Find the end line of an arrow function.

        Args:
            source: The full source code.
            start: Starting position after '=>'.

        Returns:
            The line number of the function end.
        """
        # Skip whitespace
        pos = start
        while pos < len(source) and source[pos] in " \t\n":
            pos += 1

        if pos < len(source) and source[pos] == "{":
            return self._find_block_end(source, pos + 1)

        # Single expression - find the semicolon or end of line
        semi_pos = source.find(";", pos)
        if semi_pos != -1:
            return source[:semi_pos].count("\n") + 1
        return source[:pos].count("\n") + 1

    def _parse_variables(self, source: str, result: ParseResult) -> None:
        """Parse module-level variable declarations.

        Args:
            source: The cleaned source code.
            result: The ParseResult to populate.
        """
        # Get function and class line ranges to skip variables inside them
        func_lines = set()
        for func in result.functions:
            for ln in range(func["line"], func.get("line_end", func["line"]) + 1):
                func_lines.add(ln)
        for cls in result.classes:
            for ln in range(cls["line"], cls.get("line_end", cls["line"]) + 1):
                func_lines.add(ln)

        for match in self.RE_VARIABLE.finditer(source):
            name = match.group(1)
            line = source[:match.start()].count("\n") + 1
            if line not in func_lines:
                result.variables.append({
                    "name": name,
                    "line": line,
                    "line_end": line,
                })

    def _parse_calls(self, source: str, result: ParseResult) -> None:
        """Parse function call relationships.

        Args:
            source: The cleaned source code.
            result: The ParseResult to populate.
        """
        # Keywords to skip
        skip_names = {
            "if", "for", "while", "switch", "catch", "function", "return",
            "new", "typeof", "instanceof", "delete", "void", "throw",
            "class", "import", "export", "default", "const", "let", "var",
            "true", "false", "null", "undefined", "this", "super",
            "require", "console", "process", "Math", "JSON", "Object",
            "Array", "String", "Number", "Boolean", "Promise", "Map", "Set",
        }

        for match in self.RE_CALL.finditer(source):
            callee = match.group(1)
            base_name = callee.split(".")[0]
            if base_name in skip_names:
                continue
            line = source[:match.start()].count("\n") + 1

            # Determine the caller function
            caller = "<module>"
            for func in result.functions:
                if func["line"] <= line <= func.get("line_end", func["line"]):
                    caller = func["name"]
                    break

            result.calls.append({
                "caller": caller,
                "callee": callee,
                "line": line,
            })

    def _parse_typescript(self, source: str, result: ParseResult) -> None:
        """Parse TypeScript-specific constructs.

        Args:
            source: The cleaned source code.
            result: The ParseResult to populate.
        """
        # Interfaces
        for match in self.RE_INTERFACE.finditer(source):
            name = match.group(1)
            base = match.group(2)
            line = source[:match.start()].count("\n") + 1
            result.classes.append({
                "name": name,
                "line": line,
                "line_end": line,
                "bases": [base] if base else [],
                "members": [],
                "is_interface": True,
            })

        # Type aliases
        for match in self.RE_TYPE.finditer(source):
            name = match.group(1)
            line = source[:match.start()].count("\n") + 1
            result.variables.append({
                "name": name,
                "line": line,
                "line_end": line,
                "is_type": True,
            })
