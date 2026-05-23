"""Tests for all exporters."""

import json
import os
import tempfile
import unittest

from codegraph_pilot.graph.models import CodeNode, CodeEdge, GraphData
from codegraph_pilot.export.json_exporter import JsonExporter
from codegraph_pilot.export.markdown_exporter import MarkdownExporter
from codegraph_pilot.export.html_exporter import HtmlExporter


class _ExporterTestMixin:
    """Mixin with helper methods for exporter tests."""

    def _make_graph_data(self) -> GraphData:
        """Create a sample graph for testing.

        Returns:
            A GraphData instance with sample nodes and edges.
        """
        graph = GraphData(metadata={"project": "test_project"})
        nodes = [
            CodeNode(name="main", node_type="function", file="main.py", line_start=1, line_end=10, language="python"),
            CodeNode(name="utils", node_type="module", file="utils.py", language="python"),
            CodeNode(name="Helper", node_type="class", file="helper.py", line_start=1, line_end=20, language="python"),
            CodeNode(name="config", node_type="variable", file="config.py", line_start=1, line_end=1, language="python"),
        ]
        for node in nodes:
            graph.add_node(node)

        graph.add_edge(CodeEdge(source_id=nodes[0].id, target_id=nodes[1].id, edge_type="imports"))
        graph.add_edge(CodeEdge(source_id=nodes[0].id, target_id=nodes[2].id, edge_type="calls"))
        graph.add_edge(CodeEdge(source_id=nodes[1].id, target_id=nodes[3].id, edge_type="contains"))
        return graph


class TestJsonExporter(unittest.TestCase, _ExporterTestMixin):
    """Tests for the JSON exporter."""

    def test_export_valid_json(self) -> None:
        """Test that export produces valid JSON."""
        graph = self._make_graph_data()
        exporter = JsonExporter(graph)
        output = exporter.export()

        # Should not raise
        data = json.loads(output)
        self.assertIn("nodes", data)
        self.assertIn("edges", data)
        self.assertIn("metadata", data)

    def test_export_complete_data(self) -> None:
        """Test that all nodes and edges are exported."""
        graph = self._make_graph_data()
        exporter = JsonExporter(graph)
        output = exporter.export()
        data = json.loads(output)

        self.assertEqual(len(data["nodes"]), 4)
        self.assertEqual(len(data["edges"]), 3)

    def test_export_metadata(self) -> None:
        """Test that metadata is preserved."""
        graph = self._make_graph_data()
        exporter = JsonExporter(graph)
        output = exporter.export()
        data = json.loads(output)

        self.assertEqual(data["metadata"]["project"], "test_project")


class TestMarkdownExporter(unittest.TestCase, _ExporterTestMixin):
    """Tests for the Markdown exporter."""

    def test_export_contains_header(self) -> None:
        """Test that export contains the main header."""
        graph = self._make_graph_data()
        exporter = MarkdownExporter(graph)
        output = exporter.export()

        self.assertIn("# CodeGraph-Pilot Report", output)

    def test_export_contains_summary(self) -> None:
        """Test that export contains summary section."""
        graph = self._make_graph_data()
        exporter = MarkdownExporter(graph)
        output = exporter.export()

        self.assertIn("## Summary", output)
        self.assertIn("**Total Nodes:**", output)
        self.assertIn("**Total Edges:**", output)

    def test_export_contains_statistics(self) -> None:
        """Test that export contains statistics section."""
        graph = self._make_graph_data()
        exporter = MarkdownExporter(graph)
        output = exporter.export()

        self.assertIn("## Statistics", output)
        self.assertIn("function", output)
        self.assertIn("class", output)

    def test_export_contains_nodes(self) -> None:
        """Test that export contains node tables."""
        graph = self._make_graph_data()
        exporter = MarkdownExporter(graph)
        output = exporter.export()

        self.assertIn("## Nodes", output)
        self.assertIn("main", output)
        self.assertIn("Helper", output)

    def test_export_markdown_format(self) -> None:
        """Test that output uses proper Markdown formatting."""
        graph = self._make_graph_data()
        exporter = MarkdownExporter(graph)
        output = exporter.export()

        self.assertIn("|", output)  # Tables use pipes
        self.assertIn("---", output)  # Table separators


class TestHtmlExporter(unittest.TestCase, _ExporterTestMixin):
    """Tests for the HTML exporter."""

    def test_export_valid_html(self) -> None:
        """Test that export produces valid HTML structure."""
        graph = self._make_graph_data()
        exporter = HtmlExporter(graph)
        output = exporter.export()

        self.assertIn("<!DOCTYPE html>", output)
        self.assertIn("<html", output)
        self.assertIn("</html>", output)
        self.assertIn("<head>", output)
        self.assertIn("<body>", output)

    def test_export_contains_css(self) -> None:
        """Test that export contains embedded CSS."""
        graph = self._make_graph_data()
        exporter = HtmlExporter(graph)
        output = exporter.export()

        self.assertIn("<style>", output)
        self.assertIn("</style>", output)

    def test_export_contains_title(self) -> None:
        """Test that export contains the page title."""
        graph = self._make_graph_data()
        exporter = HtmlExporter(graph)
        output = exporter.export()

        self.assertIn("CodeGraph-Pilot Report", output)

    def test_export_contains_stats(self) -> None:
        """Test that export contains statistics cards."""
        graph = self._make_graph_data()
        exporter = HtmlExporter(graph)
        output = exporter.export()

        self.assertIn("Total Nodes", output)
        self.assertIn("Total Edges", output)

    def test_export_contains_node_tables(self) -> None:
        """Test that export contains node information."""
        graph = self._make_graph_data()
        exporter = HtmlExporter(graph)
        output = exporter.export()

        self.assertIn("main", output)
        self.assertIn("Helper", output)

    def test_export_self_contained(self) -> None:
        """Test that export is self-contained (no external resources)."""
        graph = self._make_graph_data()
        exporter = HtmlExporter(graph)
        output = exporter.export()

        self.assertNotIn('<link rel="stylesheet"', output)
        self.assertNotIn('<script src=', output)

    def test_export_contains_badges(self) -> None:
        """Test that export contains color-coded badges."""
        graph = self._make_graph_data()
        exporter = HtmlExporter(graph)
        output = exporter.export()

        self.assertIn("badge-function", output)
        self.assertIn("badge-class", output)


if __name__ == "__main__":
    unittest.main()
