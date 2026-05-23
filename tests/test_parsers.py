"""Tests for all language parsers."""

import os
import tempfile
import unittest
from typing import List

from codegraph_pilot.parser.base import ParseResult
from codegraph_pilot.parser.python_parser import PythonParser
from codegraph_pilot.parser.js_parser import JsParser
from codegraph_pilot.parser.go_parser import GoParser
from codegraph_pilot.parser.java_parser import JavaParser
from codegraph_pilot.parser.rust_parser import RustParser
from codegraph_pilot.parser.cpp_parser import CppParser


class _ParserTestMixin:
    """Mixin with helper methods for parser tests."""

    parser_class = None
    language = ""
    sample_code = ""

    def _parse_sample(self, code: str) -> ParseResult:
        """Parse sample code using the parser class.

        Args:
            code: Source code string to parse.

        Returns:
            The ParseResult.
        """
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=self._get_suffix(), delete=False, encoding="utf-8"
        ) as f:
            f.write(code)
            f.flush()
            path = f.name

        try:
            parser = self.parser_class(path, self.language)
            return parser.parse()
        finally:
            os.unlink(path)

    def _get_suffix(self) -> str:
        """Get file suffix for the language."""
        suffix_map = {
            "python": ".py",
            "javascript": ".js",
            "typescript": ".ts",
            "go": ".go",
            "java": ".java",
            "rust": ".rs",
            "c": ".c",
            "cpp": ".cpp",
        }
        return suffix_map.get(self.language, ".txt")


class TestPythonParser(unittest.TestCase, _ParserTestMixin):
    """Tests for the Python AST parser."""

    parser_class = PythonParser
    language = "python"

    def test_parse_function(self) -> None:
        """Test parsing a simple function."""
        code = '''
def hello(name: str) -> str:
    """Greet someone."""
    return f"Hello, {name}!"
'''
        result = self._parse_sample(code)
        self.assertEqual(len(result.functions), 1)
        self.assertEqual(result.functions[0]["name"], "hello")
        self.assertEqual(len(result.functions[0]["parameters"]), 1)
        self.assertEqual(result.functions[0]["parameters"][0]["name"], "name")

    def test_parse_class(self) -> None:
        """Test parsing a class with methods."""
        code = '''
class Animal:
    """An animal."""

    def __init__(self, name: str):
        self.name = name

    def speak(self) -> str:
        return "..."

class Dog(Animal):
    def speak(self) -> str:
        return "Woof!"
'''
        result = self._parse_sample(code)
        self.assertEqual(len(result.classes), 2)
        self.assertEqual(result.classes[0]["name"], "Animal")
        self.assertEqual(result.classes[1]["name"], "Dog")
        self.assertEqual(result.classes[1]["bases"], ["Animal"])
        self.assertTrue(any(f["name"] == "Dog.speak" for f in result.functions))

    def test_parse_imports(self) -> None:
        """Test parsing import statements."""
        code = '''
import os
import sys
from collections import defaultdict
from typing import List, Dict
'''
        result = self._parse_sample(code)
        self.assertTrue(len(result.imports) >= 4)
        import_names = [i["name"] for i in result.imports]
        self.assertIn("os", import_names)
        self.assertIn("sys", import_names)

    def test_parse_calls(self) -> None:
        """Test parsing function calls."""
        code = '''
def foo():
    bar()
    baz.qux()

def bar():
    pass

def baz():
    pass
'''
        result = self._parse_sample(code)
        calls = [c for c in result.calls if c["callee"] in ("bar", "baz.qux")]
        self.assertTrue(len(calls) >= 1)

    def test_parse_variables(self) -> None:
        """Test parsing module-level variables."""
        code = '''
VERSION = "1.0.0"
MAX_SIZE = 100
'''
        result = self._parse_sample(code)
        self.assertEqual(len(result.variables), 2)
        var_names = [v["name"] for v in result.variables]
        self.assertIn("VERSION", var_names)
        self.assertIn("MAX_SIZE", var_names)

    def test_syntax_error_handling(self) -> None:
        """Test that syntax errors are handled gracefully."""
        code = "def broken(\n"
        result = self._parse_sample(code)
        self.assertTrue(len(result.errors) > 0)


class TestJsParser(unittest.TestCase, _ParserTestMixin):
    """Tests for the JavaScript/TypeScript parser."""

    parser_class = JsParser
    language = "javascript"

    def test_parse_function(self) -> None:
        """Test parsing a regular function."""
        code = '''
function greet(name) {
    return "Hello, " + name;
}
'''
        result = self._parse_sample(code)
        self.assertEqual(len(result.functions), 1)
        self.assertEqual(result.functions[0]["name"], "greet")

    def test_parse_arrow_function(self) -> None:
        """Test parsing arrow functions."""
        code = '''
const add = (a, b) => a + b;
const multiply = (x, y) => {
    return x * y;
};
'''
        result = self._parse_sample(code)
        self.assertTrue(len(result.functions) >= 2)
        names = [f["name"] for f in result.functions]
        self.assertIn("add", names)
        self.assertIn("multiply", names)

    def test_parse_class(self) -> None:
        """Test parsing ES6 classes."""
        code = '''
class Animal {
    constructor(name) {
        this.name = name;
    }
    speak() {
        return "...";
    }
}
class Dog extends Animal {
    speak() {
        return "Woof!";
    }
}
'''
        result = self._parse_sample(code)
        self.assertEqual(len(result.classes), 2)
        self.assertEqual(result.classes[0]["name"], "Animal")
        self.assertEqual(result.classes[1]["bases"], ["Animal"])

    def test_parse_imports(self) -> None:
        """Test parsing ES6 imports."""
        code = '''
import React from 'react';
import { useState, useEffect } from 'react';
import * as utils from './utils';
const fs = require('fs');
'''
        result = self._parse_sample(code)
        self.assertTrue(len(result.imports) >= 3)

    def test_parse_async_function(self) -> None:
        """Test parsing async functions."""
        code = '''
async function fetchData() {
    const response = await fetch(url);
    return response.json();
}
'''
        result = self._parse_sample(code)
        self.assertEqual(len(result.functions), 1)
        self.assertTrue(result.functions[0].get("is_async", False))


class TestGoParser(unittest.TestCase, _ParserTestMixin):
    """Tests for the Go language parser."""

    parser_class = GoParser
    language = "go"

    def test_parse_function(self) -> None:
        """Test parsing a Go function."""
        code = '''
package main

func add(a int, b int) int {
    return a + b
}
'''
        result = self._parse_sample(code)
        self.assertTrue(len(result.functions) >= 1)
        names = [f["name"] for f in result.functions]
        self.assertIn("add", names)

    def test_parse_struct(self) -> None:
        """Test parsing Go structs."""
        code = '''
package main

type Person struct {
    Name string
    Age  int
}
'''
        result = self._parse_sample(code)
        self.assertEqual(len(result.classes), 1)
        self.assertEqual(result.classes[0]["name"], "Person")
        self.assertEqual(result.classes[0]["kind"], "struct")

    def test_parse_interface(self) -> None:
        """Test parsing Go interfaces."""
        code = '''
package main

type Speaker interface {
    Speak() string
}
'''
        result = self._parse_sample(code)
        self.assertEqual(len(result.classes), 1)
        self.assertEqual(result.classes[0]["kind"], "interface")

    def test_parse_imports(self) -> None:
        """Test parsing Go imports."""
        code = '''
package main

import (
    "fmt"
    "os"
    "strings"
)
'''
        result = self._parse_sample(code)
        self.assertTrue(len(result.imports) >= 3)

    def test_parse_method(self) -> None:
        """Test parsing Go methods with receivers."""
        code = '''
package main

type Counter struct {
    count int
}

func (c *Counter) Increment() {
    c.count++
}
'''
        result = self._parse_sample(code)
        self.assertTrue(any("Increment" in f["name"] for f in result.functions))


class TestJavaParser(unittest.TestCase, _ParserTestMixin):
    """Tests for the Java language parser."""

    parser_class = JavaParser
    language = "java"

    def test_parse_class(self) -> None:
        """Test parsing a Java class."""
        code = '''
public class Animal {
    private String name;

    public Animal(String name) {
        this.name = name;
    }

    public String speak() {
        return "...";
    }
}
'''
        result = self._parse_sample(code)
        self.assertEqual(len(result.classes), 1)
        self.assertEqual(result.classes[0]["name"], "Animal")

    def test_parse_inheritance(self) -> None:
        """Test parsing Java inheritance."""
        code = '''
public class Dog extends Animal {
    @Override
    public String speak() {
        return "Woof!";
    }
}
'''
        result = self._parse_sample(code)
        self.assertEqual(len(result.classes), 1)
        self.assertIn("Animal", result.classes[0]["bases"])

    def test_parse_imports(self) -> None:
        """Test parsing Java imports."""
        code = '''
import java.util.List;
import java.util.ArrayList;
import java.util.Map;
'''
        result = self._parse_sample(code)
        self.assertEqual(len(result.imports), 3)

    def test_parse_interface(self) -> None:
        """Test parsing Java interfaces."""
        code = '''
public interface Speaker {
    String speak();
}
'''
        result = self._parse_sample(code)
        self.assertEqual(len(result.classes), 1)
        self.assertEqual(result.classes[0]["kind"], "interface")


class TestRustParser(unittest.TestCase, _ParserTestMixin):
    """Tests for the Rust language parser."""

    parser_class = RustParser
    language = "rust"

    def test_parse_function(self) -> None:
        """Test parsing a Rust function."""
        code = '''
fn main() {
    println!("Hello, world!");
}

fn add(a: i32, b: i32) -> i32 {
    a + b
}
'''
        result = self._parse_sample(code)
        self.assertTrue(len(result.functions) >= 2)
        names = [f["name"] for f in result.functions]
        self.assertIn("main", names)
        self.assertIn("add", names)

    def test_parse_struct(self) -> None:
        """Test parsing Rust structs."""
        code = '''
struct Person {
    name: String,
    age: u32,
}
'''
        result = self._parse_sample(code)
        self.assertEqual(len(result.classes), 1)
        self.assertEqual(result.classes[0]["kind"], "struct")

    def test_parse_enum(self) -> None:
        """Test parsing Rust enums."""
        code = '''
enum Color {
    Red,
    Green,
    Blue,
}
'''
        result = self._parse_sample(code)
        self.assertEqual(len(result.classes), 1)
        self.assertEqual(result.classes[0]["kind"], "enum")

    def test_parse_impl(self) -> None:
        """Test parsing Rust impl blocks."""
        code = '''
struct Counter {
    count: u32,
}

impl Counter {
    fn new() -> Self {
        Counter { count: 0 }
    }

    fn increment(&mut self) {
        self.count += 1;
    }
}
'''
        result = self._parse_sample(code)
        self.assertTrue(any("increment" in f["name"].lower() for f in result.functions))

    def test_parse_use_statements(self) -> None:
        """Test parsing Rust use statements."""
        code = '''
use std::collections::HashMap;
use std::fs::File;
'''
        result = self._parse_sample(code)
        self.assertTrue(len(result.imports) >= 2)


class TestCppParser(unittest.TestCase, _ParserTestMixin):
    """Tests for the C/C++ parser."""

    parser_class = CppParser
    language = "cpp"

    def test_parse_function(self) -> None:
        """Test parsing a C++ function."""
        code = '''
#include <iostream>

int add(int a, int b) {
    return a + b;
}
'''
        result = self._parse_sample(code)
        self.assertTrue(len(result.functions) >= 1)
        names = [f["name"] for f in result.functions]
        self.assertIn("add", names)

    def test_parse_class(self) -> None:
        """Test parsing a C++ class."""
        code = '''
class Animal {
private:
    std::string name;
public:
    Animal(std::string n) : name(n) {}
    virtual std::string speak() { return "..."; }
};
'''
        result = self._parse_sample(code)
        self.assertEqual(len(result.classes), 1)
        self.assertEqual(result.classes[0]["name"], "Animal")

    def test_parse_includes(self) -> None:
        """Test parsing #include directives."""
        code = '''
#include <iostream>
#include <vector>
#include <string>
#include "myheader.h"
'''
        result = self._parse_sample(code)
        self.assertTrue(len(result.imports) >= 4)

    def test_parse_struct(self) -> None:
        """Test parsing C++ structs."""
        code = '''
struct Point {
    double x;
    double y;
};
'''
        result = self._parse_sample(code)
        self.assertEqual(len(result.classes), 1)
        self.assertEqual(result.classes[0]["name"], "Point")


if __name__ == "__main__":
    unittest.main()
