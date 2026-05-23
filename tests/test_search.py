"""Tests for the search engine."""

import unittest

from codegraph_pilot.graph.models import CodeNode, CodeEdge, GraphData
from codegraph_pilot.search.engine import SearchEngine


class TestSearchEngine(unittest.TestCase):
    """Tests for the SearchEngine."""

    def _make_graph_data(self) -> GraphData:
        """Create a sample graph for testing.

        Returns:
            A GraphData instance with sample nodes and edges.
        """
        graph = GraphData()
        nodes = [
            CodeNode(name="parse", node_type="function", file="parser.py", language="python"),
            CodeNode(name="scan", node_type="function", file="scanner.py", language="python"),
            CodeNode(name="Parser", node_type="class", file="parser.py", language="python"),
            CodeNode(name="Scanner", node_type="class", file="scanner.py", language="python"),
            CodeNode(name="config", node_type="variable", file="config.py", language="python"),
            CodeNode(name="utils", node_type="module", file="utils.py", language="python"),
        ]
        for node in nodes:
            graph.add_node(node)

        graph.add_edge(CodeEdge(source_id=nodes[0].id, target_id=nodes[2].id, edge_type="calls"))
        graph.add_edge(CodeEdge(source_id=nodes[1].id, target_id=nodes[3].id, edge_type="calls"))
        return graph

    def test_exact_name_search(self) -> None:
        """Test exact name match search."""
        graph = self._make_graph_data()
        engine = SearchEngine(graph)
        results = engine.search("parse")
        self.assertTrue(len(results) > 0)
        self.assertEqual(results[0]["node"].name, "parse")

    def test_substring_search(self) -> None:
        """Test substring match search."""
        graph = self._make_graph_data()
        engine = SearchEngine(graph)
        results = engine.search("pars")
        self.assertTrue(len(results) > 0)
        names = [r["node"].name for r in results]
        self.assertTrue(any("pars" in n.lower() for n in names))

    def test_type_filter(self) -> None:
        """Test filtering by node type."""
        graph = self._make_graph_data()
        engine = SearchEngine(graph)
        results = engine.search("", node_type="class")
        self.assertTrue(len(results) > 0)
        for r in results:
            self.assertEqual(r["node"].node_type, "class")

    def test_result_limit(self) -> None:
        """Test result limit."""
        graph = self._make_graph_data()
        engine = SearchEngine(graph)
        results = engine.search("", limit=2)
        self.assertLessEqual(len(results), 2)

    def test_fuzzy_search(self) -> None:
        """Test fuzzy matching."""
        graph = self._make_graph_data()
        engine = SearchEngine(graph)
        results = engine.search("parce")  # Close to "parse"
        self.assertTrue(len(results) > 0)

    def test_levenshtein_distance(self) -> None:
        """Test Levenshtein distance calculation."""
        self.assertEqual(SearchEngine._levenshtein_distance("", ""), 0)
        self.assertEqual(SearchEngine._levenshtein_distance("abc", "abc"), 0)
        self.assertEqual(SearchEngine._levenshtein_distance("abc", "ab"), 1)
        self.assertEqual(SearchEngine._levenshtein_distance("abc", "axc"), 1)
        self.assertEqual(SearchEngine._levenshtein_distance("kitten", "sitting"), 3)

    def test_levenshtein_similarity(self) -> None:
        """Test Levenshtein similarity calculation."""
        sim = SearchEngine._levenshtein_similarity("hello", "hello")
        self.assertEqual(sim, 1.0)
        sim = SearchEngine._levenshtein_similarity("abc", "xyz")
        self.assertLess(sim, 1.0)

    def test_search_by_file(self) -> None:
        """Test searching by file path."""
        graph = self._make_graph_data()
        engine = SearchEngine(graph)
        results = engine.search_by_file("parser.py")
        self.assertTrue(len(results) > 0)
        for node in results:
            self.assertIn("parser.py", node.file)

    def test_search_by_type(self) -> None:
        """Test searching by node type."""
        graph = self._make_graph_data()
        engine = SearchEngine(graph)
        results = engine.search_by_type("variable")
        self.assertTrue(len(results) > 0)
        for node in results:
            self.assertEqual(node.node_type, "variable")

    def test_empty_query(self) -> None:
        """Test empty query returns no results."""
        graph = self._make_graph_data()
        engine = SearchEngine(graph)
        results = engine.search("")
        self.assertEqual(len(results), 0)

    def test_result_ranking(self) -> None:
        """Test that results are ranked by relevance."""
        graph = self._make_graph_data()
        engine = SearchEngine(graph)
        results = engine.search("parse")
        if len(results) > 1:
            self.assertGreaterEqual(results[0]["score"], results[1]["score"])


if __name__ == "__main__":
    unittest.main()
