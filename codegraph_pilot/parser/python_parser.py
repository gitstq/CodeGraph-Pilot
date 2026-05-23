"""Python AST-based parser for CodeGraph-Pilot."""

import ast
import logging
import os
from typing import Dict, List, Optional, Set

from codegraph_pilot.parser.base import BaseParser, ParseResult

logger = logging.getLogger(__name__)


class PythonParser(BaseParser):
    """Parser for Python source files using the ast module.

    Extracts functions, classes, imports, function calls, and module-level
    variables from Python source code.
    """

    def parse(self) -> ParseResult:
        """Parse a Python source file using the ast module.

        Returns:
            A ParseResult containing extracted functions, classes, imports,
            calls, and variables.
        """
        result = ParseResult(
            file_path=self.file_path,
            language=self.language,
        )

        source = self._read_source()

        try:
            tree = ast.parse(source, filename=self.file_path)
        except SyntaxError as e:
            result.errors.append(f"Syntax error at line {e.lineno}: {e.msg}")
            logger.warning("Syntax error in %s: %s", self.file_path, e)
            return result

        # Track all function/class names for call resolution
        defined_names: Set[str] = set()

        for node in ast.iter_child_nodes(tree):
            if isinstance(node, ast.FunctionDef) or isinstance(node, ast.AsyncFunctionDef):
                func_info = self._parse_function(node)
                result.functions.append(func_info)
                defined_names.add(func_info["name"])
            elif isinstance(node, ast.ClassDef):
                class_info = self._parse_class(node)
                result.classes.append(class_info)
                defined_names.add(class_info["name"])
                # Parse methods inside the class
                for item in ast.iter_child_nodes(node):
                    if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        method_info = self._parse_function(item, class_name=class_info["name"])
                        result.functions.append(method_info)
                        defined_names.add(f"{class_info['name']}.{method_info['name']}")
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    result.imports.append({
                        "name": alias.name,
                        "alias": alias.asname,
                        "line": node.lineno,
                    })
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ""
                for alias in node.names:
                    result.imports.append({
                        "name": f"{module}.{alias.name}" if module else alias.name,
                        "alias": alias.asname,
                        "line": node.lineno,
                        "from_module": module,
                    })
            elif isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        result.variables.append({
                            "name": target.id,
                            "line": node.lineno,
                            "line_end": getattr(node, "end_lineno", node.lineno),
                        })

        # Extract function calls
        calls = self._extract_calls(tree, defined_names)
        result.calls.extend(calls)

        return result

    def _parse_function(
        self,
        node: ast.FunctionDef | ast.AsyncFunctionDef,
        class_name: Optional[str] = None,
    ) -> Dict:
        """Parse a function definition node.

        Args:
            node: The AST function definition node.
            class_name: Optional class name if this is a method.

        Returns:
            A dictionary with function information.
        """
        args = []
        defaults_offset = len(node.args.args) - len(node.args.defaults)
        for i, arg in enumerate(node.args.args):
            if arg.arg == "self" or arg.arg == "cls":
                continue
            default_val = None
            if i >= defaults_offset:
                default_idx = i - defaults_offset
                if default_idx < len(node.args.defaults):
                    default_node = node.args.defaults[default_idx]
                    default_val = ast.unparse(default_node) if hasattr(ast, "unparse") else repr(default_node)
            args.append({
                "name": arg.arg,
                "default": default_val,
            })

        # Also handle *args and **kwargs
        if node.args.vararg:
            args.append({"name": f"*{node.args.vararg.arg}", "default": None})
        if node.args.kwarg:
            args.append({"name": f"**{node.args.kwarg.arg}", "default": None})

        full_name = f"{class_name}.{node.name}" if class_name else node.name
        decorators = []
        for dec in node.decorator_list:
            try:
                decorators.append(ast.unparse(dec) if hasattr(ast, "unparse") else repr(dec))
            except Exception:
                decorators.append(repr(dec))

        return {
            "name": full_name,
            "short_name": node.name,
            "line": node.lineno,
            "line_end": getattr(node, "end_lineno", node.lineno),
            "parameters": args,
            "decorators": decorators,
            "is_async": isinstance(node, ast.AsyncFunctionDef),
            "class_name": class_name,
            "docstring": ast.get_docstring(node),
        }

    def _parse_class(self, node: ast.ClassDef) -> Dict:
        """Parse a class definition node.

        Args:
            node: The AST class definition node.

        Returns:
            A dictionary with class information.
        """
        bases = []
        for base in node.bases:
            try:
                bases.append(ast.unparse(base) if hasattr(ast, "unparse") else repr(base))
            except Exception:
                bases.append(repr(base))

        members = []
        for item in ast.iter_child_nodes(node):
            if isinstance(item, ast.Assign):
                for target in item.targets:
                    if isinstance(target, ast.Name):
                        members.append(target.id)
            elif isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                members.append(item.name)

        decorators = []
        for dec in node.decorator_list:
            try:
                decorators.append(ast.unparse(dec) if hasattr(ast, "unparse") else repr(dec))
            except Exception:
                decorators.append(repr(dec))

        return {
            "name": node.name,
            "line": node.lineno,
            "line_end": getattr(node, "end_lineno", node.lineno),
            "bases": bases,
            "members": members,
            "decorators": decorators,
            "docstring": ast.get_docstring(node),
        }

    def _extract_calls(self, tree: ast.AST, defined_names: Set[str]) -> List[Dict]:
        """Extract function call relationships from the AST.

        Args:
            tree: The AST tree to traverse.
            defined_names: Set of defined function/class names.

        Returns:
            A list of call relationship dictionaries.
        """
        calls: List[Dict] = []
        # Map function nodes to their containing function name
        func_stack: List[str] = []

        class CallVisitor(ast.NodeVisitor):
            """AST visitor that extracts function calls."""

            def __init__(self, parent_calls: List[Dict], parent_stack: List[str], parent_defined: Set[str]) -> None:
                self.calls = parent_calls
                self.func_stack = parent_stack
                self.defined_names = parent_defined

            def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
                """Visit a function definition."""
                self.func_stack.append(node.name)
                self.generic_visit(node)
                self.func_stack.pop()

            def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
                """Visit an async function definition."""
                self.func_stack.append(node.name)
                self.generic_visit(node)
                self.func_stack.pop()

            def visit_Call(self, node: ast.Call) -> None:
                """Visit a function call."""
                caller = ".".join(self.func_stack) if self.func_stack else "<module>"
                try:
                    if isinstance(node.func, ast.Name):
                        callee = node.func.id
                    elif isinstance(node.func, ast.Attribute):
                        callee = ast.unparse(node.func) if hasattr(ast, "unparse") else repr(node.func)
                    else:
                        callee = ast.unparse(node.func) if hasattr(ast, "unparse") else repr(node.func)
                except Exception:
                    callee = repr(node.func)

                self.calls.append({
                    "caller": caller,
                    "callee": callee,
                    "line": node.lineno,
                })
                self.generic_visit(node)

        visitor = CallVisitor(calls, func_stack, defined_names)
        visitor.visit(tree)
        return calls
