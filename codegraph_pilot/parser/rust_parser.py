"""Rust language regex-based parser for CodeGraph-Pilot."""

import logging
import re
from typing import Dict, List

from codegraph_pilot.parser.base import BaseParser, ParseResult

logger = logging.getLogger(__name__)


class RustParser(BaseParser):
    """Parser for Rust source files using regex.

    Extracts functions, structs, enums, traits, impls, imports, function calls,
    and module-level variables from Rust source code.
    """

    RE_USE = re.compile(r"^use\s+([\w:]+(?:\s+as\s+\w+)?)\s*;", re.MULTILINE)
    RE_USE_WILDCARD = re.compile(r"^use\s+([\w:]+)::\*\s*;", re.MULTILINE)
    RE_FN = re.compile(
        r"(?:pub\s+)?(?:async\s+)?(?:unsafe\s+)?fn\s+(\w+)\s*(?:<[^>]*>)?\s*\(([^)]*)\)",
        re.MULTILINE,
    )
    RE_STRUCT = re.compile(
        r"(?:pub\s+)?struct\s+(\w+)(?:<[^>]*>)?\s*(?:\([^)]*\)|\{)",
        re.MULTILINE,
    )
    RE_ENUM = re.compile(
        r"(?:pub\s+)?enum\s+(\w+)(?:<[^>]*>)?\s*\{",
        re.MULTILINE,
    )
    RE_TRAIT = re.compile(
        r"(?:pub\s+)?trait\s+(\w+)(?:<[^>]*>)?(?:\s*:\s*([^{]+))?\s*\{",
        re.MULTILINE,
    )
    RE_IMPL = re.compile(
        r"(?:pub\s+)?impl(?:<[^>]*>)?\s+(\w+)(?:<[^>]*>)?\s*(?:for\s+(\w+)(?:<[^>]*>)?)?\s*\{",
        re.MULTILINE,
    )
    RE_METHOD = re.compile(
        r"(?:pub\s+)?(?:async\s+)?(?:unsafe\s+)?fn\s+(\w+)\s*(?:<[^>]*>)?\s*\(([^)]*)\)",
        re.MULTILINE,
    )
    RE_STATIC = re.compile(
        r"(?:pub\s+)?(?:const|static)\s+(\w+)",
        re.MULTILINE,
    )
    RE_CALL = re.compile(
        r"(\w+(?:::\w+)*)\s*(?:::\w+)*\(",
        re.MULTILINE,
    )
    RE_MACRO_CALL = re.compile(r"(\w+)!\s*\(", re.MULTILINE)

    def parse(self) -> ParseResult:
        """Parse a Rust source file using regex.

        Returns:
            A ParseResult containing extracted functions, structs, traits,
            imports, calls, and variables.
        """
        result = ParseResult(
            file_path=self.file_path,
            language=self.language,
        )

        source = self._read_source()
        clean_source = self._strip_comments(source)

        # Parse use statements
        self._parse_imports(clean_source, result)

        # Parse structs, enums, traits
        self._parse_types(clean_source, result)

        # Parse impl blocks and their methods
        self._parse_impls(clean_source, result)

        # Parse free functions
        self._parse_functions(clean_source, result)

        # Parse statics and constants
        self._parse_variables(clean_source, result)

        # Parse calls
        self._parse_calls(clean_source, result)

        return result

    def _strip_comments(self, source: str) -> str:
        """Remove Rust comments from source.

        Args:
            source: The source code string.

        Returns:
            Source code with comments removed.
        """
        result = re.sub(r"//.*$", "", source, flags=re.MULTILINE)
        result = re.sub(r"/\*.*?\*/", "", result, flags=re.DOTALL)
        # Remove doc comments
        result = re.sub(r"///.*$", "", result, flags=re.MULTILINE)
        result = re.sub(r"!\[.*?\]", "", result, flags=re.DOTALL)
        return result

    def _parse_imports(self, source: str, result: ParseResult) -> None:
        """Parse Rust use statements.

        Args:
            source: The cleaned source code.
            result: The ParseResult to populate.
        """
        for match in self.RE_USE.finditer(source):
            use_stmt = match.group(1)
            line = source[:match.start()].count("\n") + 1
            alias = None
            name = use_stmt
            if " as " in use_stmt:
                parts = use_stmt.split(" as ")
                name = parts[0].strip()
                alias = parts[1].strip()
            result.imports.append({
                "name": name,
                "alias": alias,
                "line": line,
            })

        for match in self.RE_USE_WILDCARD.finditer(source):
            module = match.group(1)
            line = source[:match.start()].count("\n") + 1
            result.imports.append({
                "name": f"{module}::*",
                "alias": None,
                "line": line,
            })

    def _parse_types(self, source: str, result: ParseResult) -> None:
        """Parse Rust struct, enum, and trait definitions.

        Args:
            source: The cleaned source code.
            result: The ParseResult to populate.
        """
        for match in self.RE_STRUCT.finditer(source):
            name = match.group(1)
            line = source[:match.start()].count("\n") + 1
            result.classes.append({
                "name": name,
                "line": line,
                "line_end": self._find_brace_end(source, match.end() - 1),
                "bases": [],
                "members": [],
                "kind": "struct",
            })

        for match in self.RE_ENUM.finditer(source):
            name = match.group(1)
            line = source[:match.start()].count("\n") + 1
            members = self._extract_enum_variants(source[match.end():])
            result.classes.append({
                "name": name,
                "line": line,
                "line_end": self._find_brace_end(source, match.end()),
                "bases": [],
                "members": members,
                "kind": "enum",
            })

        for match in self.RE_TRAIT.finditer(source):
            name = match.group(1)
            supertraits = match.group(2)
            line = source[:match.start()].count("\n") + 1
            bases = []
            if supertraits:
                bases.extend([t.strip() for t in supertraits.split("+") if t.strip()])
            members = self._extract_trait_methods(source[match.end():])
            result.classes.append({
                "name": name,
                "line": line,
                "line_end": self._find_brace_end(source, match.end()),
                "bases": bases,
                "members": members,
                "kind": "trait",
            })

    def _parse_impls(self, source: str, result: ParseResult) -> None:
        """Parse Rust impl blocks and extract methods.

        Args:
            source: The cleaned source code.
            result: The ParseResult to populate.
        """
        for match in self.RE_IMPL.finditer(source):
            impl_name = match.group(1)
            trait_name = match.group(2)
            line = source[:match.start()].count("\n") + 1

            # Extract impl body
            body = self._extract_block(source[match.end():])

            # Parse methods within the impl
            for method_match in self.RE_METHOD.finditer(body):
                method_name = method_match.group(1)
                params_str = method_match.group(2)
                params = self._parse_rust_params(params_str)
                method_line = body[:method_match.start()].count("\n") + line

                full_name = f"{impl_name}::{method_name}"
                if trait_name:
                    full_name = f"{impl_name}::{method_name}"

                result.functions.append({
                    "name": full_name,
                    "short_name": method_name,
                    "line": method_line,
                    "line_end": self._find_brace_end(body, method_match.end()) + line - 1,
                    "parameters": params,
                    "impl_for": impl_name,
                    "trait_name": trait_name,
                })

    def _parse_functions(self, source: str, result: ParseResult) -> None:
        """Parse Rust free functions (not in impl blocks).

        Args:
            source: The cleaned source code.
            result: The ParseResult to populate.
        """
        # Find impl block ranges to skip
        impl_ranges: List[tuple] = []
        for match in self.RE_IMPL.finditer(source):
            start = match.start()
            end = self._find_brace_end(source, match.end())
            impl_ranges.append((start, end))

        seen: set = set()
        for match in self.RE_FN.finditer(source):
            name = match.group(1)
            if name in seen:
                continue

            # Skip if inside an impl block
            pos = match.start()
            in_impl = False
            for start, end in impl_ranges:
                if start <= pos <= end:
                    in_impl = True
                    break
            if in_impl:
                continue

            seen.add(name)
            params_str = match.group(2)
            params = self._parse_rust_params(params_str)
            line = source[:match.start()].count("\n") + 1
            result.functions.append({
                "name": name,
                "line": line,
                "line_end": self._find_brace_end(source, match.end()),
                "parameters": params,
            })

    def _parse_variables(self, source: str, result: ParseResult) -> None:
        """Parse Rust module-level constants and statics.

        Args:
            source: The cleaned source code.
            result: The ParseResult to populate.
        """
        for match in self.RE_STATIC.finditer(source):
            name = match.group(1)
            line = source[:match.start()].count("\n") + 1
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
        skip_names = {
            "if", "else", "for", "while", "loop", "match", "return", "break",
            "continue", "let", "mut", "const", "static", "fn", "struct", "enum",
            "trait", "impl", "type", "use", "mod", "pub", "unsafe", "async",
            "await", "move", "ref", "self", "Self", "super", "crate", "where",
            "as", "in", "true", "false", "Some", "None", "Ok", "Err",
            "Vec", "String", "Box", "Rc", "Arc", "Option", "Result",
            "println", "eprintln", "format", "vec", "panic", "assert",
            "unimplemented", "todo", "unreachable",
        }

        for match in self.RE_CALL.finditer(source):
            callee = match.group(1)
            base = callee.split("::")[0]
            if base in skip_names:
                continue
            line = source[:match.start()].count("\n") + 1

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

    def _parse_rust_params(self, params_str: str) -> List[Dict]:
        """Parse Rust function parameters.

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
            # Remove self parameter
            if param.startswith("&self") or param == "self" or param.startswith("&mut self") or param.startswith("mut self"):
                continue
            tokens = param.split()
            if len(tokens) >= 2:
                name = tokens[-1]
                # Remove mut keyword
                if name == "mut" and len(tokens) >= 3:
                    name = tokens[-2]
                params.append({"name": name, "default": None})
            elif len(tokens) == 1:
                params.append({"name": tokens[0], "default": None})
        return params

    def _extract_block(self, body: str) -> str:
        """Extract the first top-level block from source.

        Args:
            body: Source code starting at or after opening brace.

        Returns:
            The content of the first block.
        """
        depth = 0
        text = ""
        for char in body:
            if char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
                if depth == 0:
                    break
            text += char
        return text

    def _extract_enum_variants(self, body: str) -> List[str]:
        """Extract enum variant names.

        Args:
            body: The enum body source code.

        Returns:
            A list of variant names.
        """
        variants: List[str] = []
        variant_pattern = re.compile(r"(\w+)\s*(?:\(|\{|,|$)")
        text = self._extract_block(body)
        for m in variant_pattern.finditer(text):
            name = m.group(1)
            if name not in ("pub", "struct", "enum"):
                variants.append(name)
        return variants

    def _extract_trait_methods(self, body: str) -> List[str]:
        """Extract trait method names.

        Args:
            body: The trait body source code.

        Returns:
            A list of method names.
        """
        methods: List[str] = []
        text = self._extract_block(body)
        for m in self.RE_METHOD.finditer(text):
            name = m.group(1)
            if name not in ("fn", "if", "for", "while", "match"):
                methods.append(name)
        return methods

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
