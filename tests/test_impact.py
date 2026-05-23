"""Tests for the impact predictor."""

import unittest

from codegraph_pilot.graph.models import CodeNode, CodeEdge, GraphData
from codegraph_pilot.impact.predictor import ImpactPredictor


class TestImpactPredictor(unittest.TestCase):
    """Tests for the ImpactPredictor."""

    def _make_chain_graph(self) -> GraphData:
        """Create a chain dependency graph: A -> B -> C -> D.

        Returns:
            A GraphData with a chain of dependencies.
        """
        graph = GraphData()
        nodes = [
            CodeNode(name="module_a", node_type="module", file="a.py"),
            CodeNode(name="module_b", node_type="module", file="b.py"),
            CodeNode(name="module_c", node_type="module", file="c.py"),
            CodeNode(name="module_d", node_type="module", file="d.py"),
        ]
        for node in nodes:
            graph.add_node(node)

        # A depends on B, B depends on C, C depends on D
        graph.add_edge(CodeEdge(source_id=nodes[0].id, target_id=nodes[1].id, edge_type="imports"))
        graph.add_edge(CodeEdge(source_id=nodes[1].id, target_id=nodes[2].id, edge_type="imports"))
        graph.add_edge(CodeEdge(source_id=nodes[2].id, target_id=nodes[3].id, edge_type="imports"))
        return graph

    def _make_diamond_graph(self) -> GraphData:
        """Create a diamond dependency graph: A -> B -> D, A -> C -> D.

        Returns:
            A GraphData with diamond dependencies.
        """
        graph = GraphData()
        nodes = [
            CodeNode(name="module_a", node_type="module", file="a.py"),
            CodeNode(name="module_b", node_type="module", file="b.py"),
            CodeNode(name="module_c", node_type="module", file="c.py"),
            CodeNode(name="module_d", node_type="module", file="d.py"),
        ]
        for node in nodes:
            graph.add_node(node)

        graph.add_edge(CodeEdge(source_id=nodes[0].id, target_id=nodes[1].id, edge_type="imports"))
        graph.add_edge(CodeEdge(source_id=nodes[0].id, target_id=nodes[2].id, edge_type="imports"))
        graph.add_edge(CodeEdge(source_id=nodes[1].id, target_id=nodes[3].id, edge_type="imports"))
        graph.add_edge(CodeEdge(source_id=nodes[2].id, target_id=nodes[3].id, edge_type="imports"))
        return graph

    def test_chain_impact(self) -> None:
        """Test impact prediction on a chain graph."""
        graph = self._make_chain_graph()
        predictor = ImpactPredictor(graph)
        report = predictor.predict_impact("d.py")

        # Changing D should affect C (direct), B (indirect), A (indirect)
        self.assertGreater(report["total_affected"], 0)
        self.assertGreater(report["direct_count"], 0)

    def test_diamond_impact(self) -> None:
        """Test impact prediction on a diamond graph."""
        graph = self._make_diamond_graph()
        predictor = ImpactPredictor(graph)
        report = predictor.predict_impact("d.py")

        self.assertGreater(report["total_affected"], 0)

    def test_no_impact(self) -> None:
        """Test impact prediction for a node with no dependents."""
        graph = GraphData()
        node = CodeNode(name="isolated", node_type="module", file="isolated.py")
        graph.add_node(node)

        predictor = ImpactPredictor(graph)
        report = predictor.predict_impact("isolated.py")
        self.assertEqual(report["total_affected"], 0)

    def test_impact_by_name(self) -> None:
        """Test impact prediction using node name."""
        graph = self._make_chain_graph()
        predictor = ImpactPredictor(graph)
        report = predictor.predict_impact("module_d")
        self.assertGreater(report["total_affected"], 0)

    def test_impact_severity(self) -> None:
        """Test that severity levels are correctly assigned."""
        graph = self._make_chain_graph()
        predictor = ImpactPredictor(graph)
        report = predictor.predict_impact("d.py", max_depth=3)

        severities = [item["severity"] for item in report["affected_nodes"]]
        self.assertIn("HIGH", severities)

    def test_max_depth_limit(self) -> None:
        """Test that max_depth limits the impact analysis."""
        graph = self._make_chain_graph()
        predictor = ImpactPredictor(graph)

        report_shallow = predictor.predict_impact("d.py", max_depth=1)
        report_deep = predictor.predict_impact("d.py", max_depth=3)

        self.assertLessEqual(report_shallow["total_affected"], report_deep["total_affected"])

    def test_multi_impact(self) -> None:
        """Test combined impact of multiple changes."""
        graph = self._make_diamond_graph()
        predictor = ImpactPredictor(graph)
        report = predictor.predict_multi_impact(["b.py", "c.py"])
        self.assertGreater(report["total_affected"], 0)

    def test_unknown_target(self) -> None:
        """Test impact prediction for an unknown target."""
        graph = self._make_chain_graph()
        predictor = ImpactPredictor(graph)
        report = predictor.predict_impact("nonexistent.py")
        self.assertEqual(report["total_affected"], 0)

    def test_impact_radius(self) -> None:
        """Test impact radius calculation."""
        graph = self._make_chain_graph()
        predictor = ImpactPredictor(graph)
        report = predictor.predict_impact("d.py", max_depth=3)
        self.assertGreater(report["impact_radius"], 0)


if __name__ == "__main__":
    unittest.main()
