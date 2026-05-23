"""C/C++ language regex-based parser for CodeGraph-Pilot."""

import logging
import re
from typing import Dict, List

from codegraph_pilot.parser.base import BaseParser, ParseResult

logger = logging.getLogger(__name__)


class CppParser(BaseParser):
    """Parser for C and C++ source files using regex.

    Extracts functions, classes/structs, includes, function calls, and
    file-level variables from C/C++ source code.
    """

    RE_INCLUDE = re.compile(r'^#include\s*[<"]([^>"]+)[>"]', re.MULTILINE)
    RE_INCLUDE_DEFINE = re.compile(r"^#define\s+(\w+)", re.MULTILINE)
    RE_NAMESPACE = re.compile(r"^namespace\s+(\w+)\s*\{", re.MULTILINE)
    RE_CLASS = re.compile(
        r"(?:class|struct)\s+(\w+)(?:\s*:\s*(?:public|private|protected)\s+(\w+))?\s*\{",
        re.MULTILINE,
    )
    RE_FUNCTION = re.compile(
        r"(?:(?:static|inline|extern|virtual|const|constexpr)\s+)*"
        r"(?:[\w:]+(?:<[^>]*>)?(?:\s*\*)?)\s+(\w+)\s*\(([^)]*)\)\s*(?:const)?\s*(?:override)?\s*\{",
        re.MULTILINE,
    )
    RE_CONSTRUCTOR = re.compile(
        r"(\w+)::(\w+)\s*\(([^)]*)\)\s*(?::\s*[^{]+)?\{",
        re.MULTILINE,
    )
    RE_VARIABLE = re.compile(
        r"(?:(?:static|extern|const|constexpr|volatile)\s+)*"
        r"([\w:]+(?:<[^>]*>)?(?:\s*\*)?)\s+(\w+)\s*[;=]",
        re.MULTILINE,
    )
    RE_TYPEDEF = re.compile(r"typedef\s+.*?(\w+)\s*;", re.MULTILINE)
    RE_USING = re.compile(r"using\s+(\w+)\s*=", re.MULTILINE)
    RE_CALL = re.compile(
        r"(\w+(?:::\w+)*)\s*\(",
        re.MULTILINE,
    )
    RE_TEMPLATE = re.compile(r"template\s*<[^>]*>", re.MULTILINE)

    def parse(self) -> ParseResult:
        """Parse a C/C++ source file using regex.

        Returns:
            A ParseResult containing extracted functions, classes, includes,
            calls, and variables.
        """
        result = ParseResult(
            file_path=self.file_path,
            language=self.language,
        )

        source = self._read_source()
        clean_source = self._strip_comments(source)

        # Parse includes
        self._parse_includes(clean_source, result)

        # Parse classes and structs
        self._parse_classes(clean_source, result)

        # Parse functions
        self._parse_functions(clean_source, result)

        # Parse variables
        self._parse_variables(clean_source, result)

        # Parse typedefs and usings
        self._parse_type_aliases(clean_source, result)

        # Parse calls
        self._parse_calls(clean_source, result)

        return result

    def _strip_comments(self, source: str) -> str:
        """Remove C/C++ comments from source.

        Args:
            source: The source code string.

        Returns:
            Source code with comments removed.
        """
        result = re.sub(r"//.*$", "", source, flags=re.MULTILINE)
        result = re.sub(r"/\*.*?\*/", "", result, flags=re.DOTALL)
        # Remove preprocessor directives except includes
        result = re.sub(r"^#(?!(include|define)).*$", "", result, flags=re.MULTILINE)
        return result

    def _parse_includes(self, source: str, result: ParseResult) -> None:
        """Parse C/C++ #include directives.

        Args:
            source: The cleaned source code.
            result: The ParseResult to populate.
        """
        for match in self.RE_INCLUDE.finditer(source):
            include_path = match.group(1)
            line = source[:match.start()].count("\n") + 1
            result.imports.append({
                "name": include_path,
                "alias": None,
                "line": line,
            })

        for match in self.RE_INCLUDE_DEFINE.finditer(source):
            name = match.group(1)
            line = source[:match.start()].count("\n") + 1
            result.imports.append({
                "name": name,
                "alias": None,
                "line": line,
                "is_define": True,
            })

    def _parse_classes(self, source: str, result: ParseResult) -> None:
        """Parse C++ class and struct definitions.

        Args:
            source: The cleaned source code.
            result: The ParseResult to populate.
        """
        for match in self.RE_CLASS.finditer(source):
            name = match.group(1)
            base = match.group(2)
            line = source[:match.start()].count("\n") + 1
            bases = [base] if base else []
            members = self._extract_class_members(source[match.end():])
            result.classes.append({
                "name": name,
                "line": line,
                "line_end": self._find_brace_end(source, match.end()),
                "bases": bases,
                "members": members,
            })

    def _extract_class_members(self, body: str) -> List[str]:
        """Extract member names from a class/struct body.

        Args:
            body: The class body source code.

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

        # Extract method names
        method_pattern = re.compile(
            r"(?:(?:static|virtual|inline|const|constexpr)\s+)*"
            r"[\w:]+(?:<[^>]*>)?(?:\s*\*)?\s+(\w+)\s*\("
        )
        for m in method_pattern.finditer(text):
            name = m.group(1)
            if name not in ("if", "for", "while", "switch", "class", "struct", "return"):
                members.append(name)

        # Extract field names
        field_pattern = re.compile(
            r"([\w:]+(?:<[^>]*>)?(?:\s*\*)?)\s+(\w+)\s*[;=]"
        )
        for m in field_pattern.finditer(text):
            name = m.group(2)
            if name not in ("public", "private", "protected", "static", "const", "virtual"):
                members.append(name)

        return members

    def _parse_functions(self, source: str, result: ParseResult) -> None:
        """Parse C/C++ function definitions.

        Args:
            source: The cleaned source code.
            result: The ParseResult to populate.
        """
        seen: set = set()

        # Skip keywords that look like return types
        cpp_keywords = {
            "if", "for", "while", "switch", "case", "default", "return",
            "class", "struct", "enum", "union", "namespace", "using",
            "typedef", "template", "public", "private", "protected",
            "virtual", "override", "const", "static", "extern", "inline",
            "new", "delete", "try", "catch", "throw", "else", "do",
            "sizeof", "typeof",
        }

        for match in self.RE_FUNCTION.finditer(source):
            name = match.group(1)
            if name in cpp_keywords or name in seen:
                continue
            seen.add(name)
            params_str = match.group(2)
            params = self._parse_cpp_params(params_str)
            line = source[:match.start()].count("\n") + 1
            result.functions.append({
                "name": name,
                "line": line,
                "line_end": self._find_brace_end(source, match.end()),
                "parameters": params,
            })

        # Constructor definitions (ClassName::ClassName(...))
        for match in self.RE_CONSTRUCTOR.finditer(source):
            class_name = match.group(1)
            func_name = match.group(2)
            if class_name == func_name:
                full_name = f"{class_name}::{func_name}"
                if full_name in seen:
                    continue
                seen.add(full_name)
                params_str = match.group(3)
                params = self._parse_cpp_params(params_str)
                line = source[:match.start()].count("\n") + 1
                result.functions.append({
                    "name": full_name,
                    "line": line,
                    "line_end": self._find_brace_end(source, match.end()),
                    "parameters": params,
                    "is_constructor": True,
                })

    def _parse_cpp_params(self, params_str: str) -> List[Dict]:
        """Parse C/C++ function parameters.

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
                # Remove pointer/reference markers
                name = name.lstrip("*&")
                params.append({"name": name, "default": None})
        return params

    def _parse_variables(self, source: str, result: ParseResult) -> None:
        """Parse C/C++ file-level variables.

        Args:
            source: The cleaned source code.
            result: The ParseResult to populate.
        """
        skip_types = {
            "if", "for", "while", "switch", "case", "return", "class",
            "struct", "enum", "namespace", "using", "typedef", "template",
            "public", "private", "protected", "virtual", "const",
            "static", "extern", "inline", "int", "char", "void", "long",
            "short", "float", "double", "unsigned", "signed", "bool",
            "auto", "register", "volatile",
        }

        # Get function and class ranges to skip
        skip_ranges: List[tuple] = []
        for func in result.functions:
            skip_ranges.append((func["line"], func.get("line_end", func["line"])))
        for cls in result.classes:
            skip_ranges.append((cls["line"], cls.get("line_end", cls["line"])))

        for match in self.RE_VARIABLE.finditer(source):
            type_name = match.group(1)
            var_name = match.group(2)
            if var_name in skip_types or type_name in skip_types:
                continue
            line = source[:match.start()].count("\n") + 1

            # Skip if inside a function or class
            in_range = False
            for start, end in skip_ranges:
                if start <= line <= end:
                    in_range = True
                    break
            if in_range:
                continue

            result.variables.append({
                "name": var_name,
                "line": line,
                "line_end": line,
                "type": type_name,
            })

    def _parse_type_aliases(self, source: str, result: ParseResult) -> None:
        """Parse typedef and using declarations.

        Args:
            source: The cleaned source code.
            result: The ParseResult to populate.
        """
        for match in self.RE_TYPEDEF.finditer(source):
            name = match.group(1)
            line = source[:match.start()].count("\n") + 1
            result.variables.append({
                "name": name,
                "line": line,
                "line_end": line,
                "is_typedef": True,
            })

        for match in self.RE_USING.finditer(source):
            name = match.group(1)
            line = source[:match.start()].count("\n") + 1
            result.variables.append({
                "name": name,
                "line": line,
                "line_end": line,
                "is_using": True,
            })

    def _parse_calls(self, source: str, result: ParseResult) -> None:
        """Parse function call relationships.

        Args:
            source: The cleaned source code.
            result: The ParseResult to populate.
        """
        skip_names = {
            "if", "for", "while", "switch", "case", "default", "return",
            "class", "struct", "enum", "union", "namespace", "sizeof",
            "new", "delete", "try", "catch", "throw", "else", "do",
            "printf", "scanf", "fprintf", "sprintf", "snprintf",
            "malloc", "calloc", "realloc", "free",
            "memcpy", "memset", "memmove", "memcmp",
            "strlen", "strcpy", "strncpy", "strcat", "strcmp",
            "std", "cout", "cin", "cerr", "endl",
            "NULL", "true", "false", "this",
            "int", "char", "void", "long", "short", "float", "double",
            "unsigned", "signed", "bool", "auto",
        }

        for match in self.RE_CALL.finditer(source):
            callee = match.group(1)
            base = callee.split("::")[0]
            if base in skip_names:
                continue
            line = source[:match.start()].count("\n") + 1

            caller = "<file>"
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
