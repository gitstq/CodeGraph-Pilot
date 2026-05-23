"""Tests for the graph engine."""

import json
import os
import tempfile
import unittest

from codegraph_pilot.graph.models import CodeEdge, CodeNode, GraphData
from codegraph_pilot.graph.engine import GraphEngine
from codegraph_pilot.graph.analyzer import DependencyAnalyzer
from codegraph_pilot.parser.base import ParseResult


class TestCodeNode(unittest.TestCase):
    """Tests for the CodeNode model."""

    def test_create_node(self) -> None:
        """Test creating a CodeNode."""
        node = CodeNode(name="test_func", node_type="function", file="test.py", line_start=1, line_end=10)
        self.assertEqual(node.name, "test_func")
        self.assertEqual(node.node_type, "function")
        self.assertTrue(len(node.id) > 0)

    def test_to_dict(self) -> None:
        """Test node serialization to dictionary."""
        node = CodeNode(name="test", node_type="function")
        d = node.to_dict()
        self.assertEqual(d["name"], "test")
        self.assertEqual(d["node_type"], "function")
        self.assertIn("id", d)

    def test_from_dict(self) -> None:
        """Test node deserialization from dictionary."""
        data = {"id": "abc123", "name": "test", "node_type": "class", "file": "test.py", "line_start": 1, "line_end": 5, "language": "python", "metadata": {}}
        node = CodeNode.from_dict(data)
        self.assertEqual(node.id, "abc123")
        self.assertEqual(node.name, "test")
        self.assertEqual(node.node_type, "class")

    def test_equality(self) -> None:
        """Test node equality by ID."""
        n1 = CodeNode(id="same", name="a")
        n2 = CodeNode(id="same", name="b")
        n3 = CodeNode(id="diff", name="a")
        self.assertEqual(n1, n2)
        self.assertNotEqual(n1, n3)


class TestCodeEdge(unittest.TestCase):
    """Tests for the CodeEdge model."""

    def test_create_edge(self) -> None:
        """Test creating a CodeEdge."""
        edge = CodeEdge(source_id="a", target_id="b", edge_type="calls")
        self.assertEqual(edge.source_id, "a")
        self.assertEqual(edge.target_id, "b")
        self.assertEqual(edge.edge_type, "calls")

    def test_to_dict(self) -> None:
        """Test edge serialization."""
        edge = CodeEdge(source_id="a", target_id="b", edge_type="imports", weight=2.0)
        d = edge.to_dict()
        self.assertEqual(d["source_id"], "a")
        self.assertEqual(d["weight"], 2.0)

    def test_from_dict(self) -> None:
        """Test edge deserialization."""
        data = {"source_id": "x", "target_id": "y", "edge_type": "contains", "weight": 1.0, "metadata": {}}
        edge = CodeEdge.from_dict(data)
        self.assertEqual(edge.source_id, "x")
        self.assertEqual(edge.edge_type, "contains")


class TestGraphData(unittest.TestCase):
    """Tests for the GraphData model."""

    def test_add_and_get_node(self) -> None:
        """Test adding and retrieving nodes."""
        graph = GraphData()
        node = CodeNode(name="test", node_type="function")
        graph.add_node(node)
        retrieved = graph.get_node(node.id)
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.name, "test")

    def test_remove_node(self) -> None:
        """Test removing a node and its edges."""
        graph = GraphData()
        n1 = CodeNode(name="a", node_type="function")
        n2 = CodeNode(name="b", node_type="function")
        graph.add_node(n1)
        graph.add_node(n2)
        graph.add_edge(CodeEdge(source_id=n1.id, target_id=n2.id, edge_type="calls"))
        graph.remove_node(n1.id)
        self.assertIsNone(graph.get_node(n1.id))
        self.assertEqual(len(graph.edges), 0)

    def test_serialization(self) -> None:
        """Test JSON serialization and deserialization."""
        graph = GraphData(metadata={"test": True})
        n1 = CodeNode(name="func_a", node_type="function", file="a.py")
        n2 = CodeNode(name="func_b", node_type="function", file="b.py")
        graph.add_node(n1)
        graph.add_node(n2)
        graph.add_edge(CodeEdge(source_id=n1.id, target_id=n2.id, edge_type="calls"))

        json_str = graph.to_json()
        restored = GraphData.from_json(json_str)

        self.assertEqual(len(restored.nodes), 2)
        self.assertEqual(len(restored.edges), 1)
        self.assertEqual(restored.metadata["test"], True)


class TestGraphEngine(unittest.TestCase):
    """Tests for the GraphEngine."""

    def _make_parse_result(self) -> ParseResult:
        """Create a sample parse result for testing.

        Returns:
            A ParseResult with sample data.
        """
        return ParseResult(
            file_path="/tmp/test.py",
            language="python",
            functions=[
                {"name": "func_a", "line": 1, "line_end": 5, "parameters": []},
                {"name": "func_b", "line": 7, "line_end": 10, "parameters": []},
            ],
            classes=[
                {"name": "MyClass", "line": 12, "line_end": 20, "bases": [], "members": ["method_x"]},
            ],
            imports=[
                {"name": "os", "line": 1},
                {"name": "sys", "line": 2},
            ],
            calls=[
                {"caller": "func_a", "callee": "func_b", "line": 3},
            ],
            variables=[
                {"name": "VERSION", "line": 1, "line_end": 1},
            ],
        )

    def test_add_parse_result(self) -> None:
        """Test adding a parse result to the engine."""
        engine = GraphEngine()
        result = self._make_parse_result()
        engine.add_parse_result(result)

        stats = engine.get_stats()
        self.assertGreater(stats["total_nodes"], 0)
        self.assertGreater(stats["total_edges"], 0)

    def test_find_node(self) -> None:
        """Test finding a node by ID."""
        engine = GraphEngine()
        result = self._make_parse_result()
        engine.add_parse_result(result)

        nodes = engine.find_nodes_by_name("func_a")
        self.assertTrue(len(nodes) > 0)
        self.assertEqual(nodes[0].name, "func_a")

    def test_find_neighbors(self) -> None:
        """Test finding neighboring nodes."""
        engine = GraphEngine()
        result = self._make_parse_result()
        engine.add_parse_result(result)

        nodes = engine.find_nodes_by_name("func_a")
        if nodes:
            neighbors = engine.find_neighbors(nodes[0].id)
            neighbor_names = [n.name for n in neighbors]
            self.assertIn("func_b", neighbor_names)

    def test_find_path(self) -> None:
        """Test finding a path between nodes."""
        engine = GraphEngine()
        result = self._make_parse_result()
        engine.add_parse_result(result)

        nodes_a = engine.find_nodes_by_name("func_a")
        nodes_b = engine.find_nodes_by_name("func_b")
        if nodes_a and nodes_b:
            path = engine.find_path(nodes_a[0].id, nodes_b[0].id)
            self.assertIsNotNone(path)
            self.assertGreater(len(path), 1)

    def test_save_and_load(self) -> None:
        """Test saving and loading graph data."""
        engine = GraphEngine()
        result = self._make_parse_result()
        engine.add_parse_result(result)

        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            path = f.name

        try:
            engine.save(path)
            loaded = GraphEngine.load(path)
            self.assertEqual(len(loaded.graph_data.nodes), len(engine.graph_data.nodes))
            self.assertEqual(len(loaded.graph_data.edges), len(engine.graph_data.edges))
        finally:
            os.unlink(path)

    def test_get_stats(self) -> None:
        """Test computing graph statistics."""
        engine = GraphEngine()
        result = self._make_parse_result()
        engine.add_parse_result(result)

        stats = engine.get_stats()
        self.assertIn("total_nodes", stats)
        self.assertIn("total_edges", stats)
        self.assertIn("languages", stats)
        self.assertGreater(stats["total_nodes"], 0)


class TestDependencyAnalyzer(unittest.TestCase):
    """Tests for the DependencyAnalyzer."""

    def test_file_dependencies(self) -> None:
        """Test computing file dependencies."""
        graph = GraphData()
        n1 = CodeNode(name="a.py", node_type="module", file="/tmp/a.py")
        n2 = CodeNode(name="b.py", node_type="module", file="/tmp/b.py")
        n3 = CodeNode(name="c.py", node_type="module", file="/tmp/c.py")
        graph.add_node(n1)
        graph.add_node(n2)
        graph.add_node(n3)
        graph.add_edge(CodeEdge(source_id=n1.id, target_id=n2.id, edge_type="imports"))
        graph.add_edge(CodeEdge(source_id=n2.id, target_id=n3.id, edge_type="calls"))

        analyzer = DependencyAnalyzer(graph)
        deps = analyzer.get_file_dependencies("/tmp/a.py")
        self.assertIn("/tmp/b.py", deps["depends_on"])

    def test_cohesion(self) -> None:
        """Test computing cohesion metric."""
        graph = GraphData()
        n1 = CodeNode(name="func_a", node_type="function", file="/tmp/test.py")
        n2 = CodeNode(name="func_b", node_type="function", file="/tmp/test.py")
        graph.add_node(n1)
        graph.add_node(n2)
        graph.add_edge(CodeEdge(source_id=n1.id, target_id=n2.id, edge_type="calls"))

        analyzer = DependencyAnalyzer(graph)
        cohesion = analyzer.get_cohesion("/tmp/test.py")
        self.assertGreater(cohesion, 0.0)

    def test_complexity_metrics(self) -> None:
        """Test computing complexity metrics."""
        graph = GraphData()
        n1 = CodeNode(name="a", node_type="function", file="a.py")
        n2 = CodeNode(name="b", node_type="function", file="b.py")
        graph.add_node(n1)
        graph.add_node(n2)
        graph.add_edge(CodeEdge(source_id=n1.id, target_id=n2.id, edge_type="calls"))

        analyzer = DependencyAnalyzer(graph)
        metrics = analyzer.get_complexity_metrics()
        self.assertIn("density", metrics)
        self.assertIn("avg_degree", metrics)
        self.assertGreaterEqual(metrics["density"], 0.0)


if __name__ == "__main__":
    unittest.main()
