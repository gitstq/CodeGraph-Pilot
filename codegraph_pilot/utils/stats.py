"""Statistics calculator for CodeGraph-Pilot."""

import os
from collections import defaultdict
from typing import Any, Dict, List, Optional

from codegraph_pilot.graph.models import GraphData


class StatsCalculator:
    """Calculates statistics about the code knowledge graph and codebase.

    Provides metrics for lines of code, files per language, node/edge
    distributions, and complexity metrics.
    """

    def __init__(self, graph_data: GraphData) -> None:
        """Initialize the statistics calculator.

        Args:
            graph_data: The graph data to analyze.
        """
        self.graph_data = graph_data

    def calculate(self) -> Dict[str, Any]:
        """Calculate comprehensive statistics about the codebase.

        Returns:
            A dictionary with all computed statistics.
        """
        stats: Dict[str, Any] = {
            "total_files": 0,
            "total_nodes": 0,
            "total_edges": 0,
            "total_lines": 0,
            "language_breakdown": {},
            "node_type_breakdown": {},
            "edge_type_breakdown": {},
            "complexity": {},
        }

        # Basic counts
        stats["total_nodes"] = len(self.graph_data.nodes)
        stats["total_edges"] = len(self.graph_data.edges)

        # Count by type
        node_types: Dict[str, int] = defaultdict(int)
        edge_types: Dict[str, int] = defaultdict(int)
        languages: Dict[str, Dict[str, int]] = defaultdict(lambda: {"files": 0, "nodes": 0, "lines": 0})
        files: set = set()

        for node in self.graph_data.nodes.values():
            node_types[node.node_type] += 1
            if node.file:
                files.add(node.file)
            if node.language:
                languages[node.language]["nodes"] += 1

        for edge in self.graph_data.edges:
            edge_types[edge.edge_type] += 1

        stats["total_files"] = len(files)
        stats["node_type_breakdown"] = dict(node_types)
        stats["edge_type_breakdown"] = dict(edge_types)

        # Count lines per file
        total_lines = 0
        for file_path in files:
            try:
                with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                    lines = sum(1 for _ in f)
                total_lines += lines

                # Determine language from extension
                _, ext = os.path.splitext(file_path)
                ext = ext.lower()
                lang_map = {
                    ".py": "python", ".js": "javascript", ".ts": "typescript",
                    ".go": "go", ".java": "java", ".rs": "rust",
                    ".c": "c", ".cpp": "cpp", ".cc": "cpp", ".cxx": "cpp",
                    ".h": "c", ".hpp": "cpp",
                }
                lang = lang_map.get(ext, "unknown")
                languages[lang]["files"] += 1
                languages[lang]["lines"] += lines
            except (IOError, OSError):
                pass

        stats["total_lines"] = total_lines
        stats["language_breakdown"] = dict(languages)

        # Complexity metrics
        stats["complexity"] = self._calculate_complexity()

        return stats

    def _calculate_complexity(self) -> Dict[str, float]:
        """Calculate complexity metrics for the codebase.

        Returns:
            A dictionary with complexity metric values.
        """
        total_nodes = len(self.graph_data.nodes)
        total_edges = len(self.graph_data.edges)

        if total_nodes == 0:
            return {
                "graph_density": 0.0,
                "avg_node_degree": 0.0,
                "edges_per_node": 0.0,
            }

        # Graph density: actual edges / maximum possible edges
        max_edges = total_nodes * (total_nodes - 1)
        density = total_edges / max_edges if max_edges > 0 else 0.0

        # Average node degree
        degree_sum = 0
        degree_count: Dict[str, int] = defaultdict(int)
        for edge in self.graph_data.edges:
            degree_count[edge.source_id] += 1
            degree_count[edge.target_id] += 1
            degree_sum += 2

        avg_degree = degree_sum / total_nodes

        # Edges per node
        edges_per_node = total_edges / total_nodes

        return {
            "graph_density": density,
            "avg_node_degree": avg_degree,
            "edges_per_node": edges_per_node,
        }

    def get_file_stats(self, file_path: str) -> Dict[str, Any]:
        """Get statistics for a specific file.

        Args:
            file_path: The file path to analyze.

        Returns:
            A dictionary with file-specific statistics.
        """
        nodes = [
            n for n in self.graph_data.nodes.values()
            if n.file == file_path
        ]

        edges_in = [
            e for e in self.graph_data.edges
            if any(n.id == e.source_id or n.id == e.target_id for n in nodes)
        ]

        lines = 0
        try:
            with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                lines = sum(1 for _ in f)
        except (IOError, OSError):
            pass

        node_types: Dict[str, int] = defaultdict(int)
        for node in nodes:
            node_types[node.node_type] += 1

        return {
            "file": file_path,
            "lines": lines,
            "nodes": len(nodes),
            "edges": len(edges_in),
            "node_types": dict(node_types),
        }
