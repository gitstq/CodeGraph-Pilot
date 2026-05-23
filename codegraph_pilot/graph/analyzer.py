"""Dependency analyzer for the code knowledge graph."""

import logging
from collections import defaultdict
from typing import Any, Dict, List, Optional, Set, Tuple

from codegraph_pilot.graph.models import GraphData

logger = logging.getLogger(__name__)


class DependencyAnalyzer:
    """Analyzes dependencies and computes coupling/cohesion metrics.

    Provides methods for calculating afferent/efferent coupling,
    instability, and cohesion metrics for modules and files.
    """

    def __init__(self, graph_data: GraphData) -> None:
        """Initialize the dependency analyzer.

        Args:
            graph_data: The graph data to analyze.
        """
        self.graph_data = graph_data
        self._file_nodes: Dict[str, List[str]] = defaultdict(list)
        self._build_file_index()

    def _build_file_index(self) -> None:
        """Build an index mapping file paths to node IDs."""
        for node_id, node in self.graph_data.nodes.items():
            if node.file:
                self._file_nodes[node.file].append(node_id)

    def get_file_dependencies(self, file_path: str) -> Dict[str, Any]:
        """Get all dependencies for a specific file.

        Args:
            file_path: The file path to analyze.

        Returns:
            A dictionary with dependency information.
        """
        node_ids = self._file_nodes.get(file_path, [])
        if not node_ids:
            return {"file": file_path, "depends_on": [], "depended_by": [], "coupling": 0.0}

        # Find outgoing dependencies (what this file depends on)
        depends_on_files: Set[str] = set()
        depended_by_files: Set[str] = set()

        for node_id in node_ids:
            for edge in self.graph_data.edges:
                if edge.source_id == node_id and edge.edge_type in ("imports", "calls"):
                    target = self.graph_data.nodes.get(edge.target_id)
                    if target and target.file != file_path:
                        depends_on_files.add(target.file)
                if edge.target_id == node_id and edge.edge_type in ("imports", "calls"):
                    source = self.graph_data.nodes.get(edge.source_id)
                    if source and source.file != file_path:
                        depended_by_files.add(source.file)

        # Calculate coupling
        total_deps = len(depends_on_files) + len(depended_by_files)
        max_possible = total_deps if total_deps > 0 else 1
        coupling = total_deps / max_possible

        return {
            "file": file_path,
            "depends_on": sorted(depends_on_files),
            "depended_by": sorted(depended_by_files),
            "afferent_coupling": len(depended_by_files),  # Ca: incoming
            "efferent_coupling": len(depends_on_files),   # Ce: outgoing
            "coupling": coupling,
            "instability": len(depends_on_files) / max(len(depends_on_files) + len(depended_by_files), 1),
        }

    def get_all_dependencies(self) -> Dict[str, Dict[str, Any]]:
        """Get dependency information for all files.

        Returns:
            A dictionary mapping file paths to dependency info.
        """
        result: Dict[str, Dict[str, Any]] = {}
        for file_path in self._file_nodes:
            result[file_path] = self.get_file_dependencies(file_path)
        return result

    def get_coupling_matrix(self) -> Dict[str, Dict[str, float]]:
        """Compute a coupling matrix between files.

        Returns:
            A nested dictionary where keys are file paths and values
            are dictionaries mapping dependent files to coupling scores.
        """
        matrix: Dict[str, Dict[str, float]] = defaultdict(lambda: defaultdict(float))

        for edge in self.graph_data.edges:
            if edge.edge_type not in ("imports", "calls"):
                continue
            source = self.graph_data.nodes.get(edge.source_id)
            target = self.graph_data.nodes.get(edge.target_id)
            if source and target and source.file and target.file and source.file != target.file:
                matrix[source.file][target.file] += edge.weight

        return {k: dict(v) for k, v in matrix.items()}

    def get_most_coupled_files(self, top_n: int = 10) -> List[Dict[str, Any]]:
        """Find the most coupled files in the codebase.

        Args:
            top_n: Number of top files to return.

        Returns:
            A list of dictionaries with file coupling info, sorted by coupling.
        """
        all_deps = self.get_all_dependencies()
        file_couplings = []
        for file_path, info in all_deps.items():
            total = info["afferent_coupling"] + info["efferent_coupling"]
            file_couplings.append({
                "file": file_path,
                "total_coupling": total,
                "afferent": info["afferent_coupling"],
                "efferent": info["efferent_coupling"],
                "instability": info["instability"],
            })

        file_couplings.sort(key=lambda x: x["total_coupling"], reverse=True)
        return file_couplings[:top_n]

    def get_cohesion(self, file_path: str) -> float:
        """Calculate the cohesion metric for a file.

        Cohesion measures how closely related the elements within a file are.
        Higher values indicate better cohesion.

        Args:
            file_path: The file path to analyze.

        Returns:
            A cohesion score between 0.0 and 1.0.
        """
        node_ids = self._file_nodes.get(file_path, [])
        if len(node_ids) <= 1:
            return 1.0

        # Count internal edges (edges between nodes in the same file)
        internal_edges = 0
        total_possible = len(node_ids) * (len(node_ids) - 1)

        node_id_set = set(node_ids)
        for edge in self.graph_data.edges:
            if edge.source_id in node_id_set and edge.target_id in node_id_set:
                internal_edges += 1

        if total_possible == 0:
            return 1.0

        return internal_edges / total_possible

    def get_layered_architecture(self) -> Dict[str, List[str]]:
        """Detect layered architecture based on dependency patterns.

        Returns:
            A dictionary mapping layer names to lists of file paths.
        """
        deps = self.get_all_dependencies()

        # Calculate instability for each file
        file_instability: Dict[str, float] = {}
        for file_path, info in deps.items():
            file_instability[file_path] = info["instability"]

        # Group files into layers based on instability
        layers: Dict[str, List[str]] = {
            "stable": [],      # Low instability (many dependents, few dependencies)
            "moderate": [],    # Medium instability
            "unstable": [],    # High instability (many dependencies, few dependents)
        }

        for file_path, instability in file_instability.items():
            if instability < 0.3:
                layers["stable"].append(file_path)
            elif instability < 0.7:
                layers["moderate"].append(file_path)
            else:
                layers["unstable"].append(file_path)

        return layers

    def get_complexity_metrics(self) -> Dict[str, float]:
        """Calculate overall complexity metrics for the codebase.

        Returns:
            A dictionary with complexity metric names and values.
        """
        total_nodes = len(self.graph_data.nodes)
        total_edges = len(self.graph_data.edges)

        if total_nodes == 0:
            return {
                "density": 0.0,
                "avg_degree": 0.0,
                "connectivity": 0.0,
                "avg_coupling": 0.0,
                "avg_cohesion": 0.0,
            }

        # Graph density
        max_edges = total_nodes * (total_nodes - 1)
        density = total_edges / max_edges if max_edges > 0 else 0.0

        # Average degree
        avg_degree = (2 * total_edges) / total_nodes

        # Connectivity (ratio of connected node pairs)
        connected_pairs = 0
        total_pairs = 0
        node_ids = list(self.graph_data.nodes.keys())
        for i, nid1 in enumerate(node_ids):
            for nid2 in node_ids[i + 1:]:
                total_pairs += 1
                # Check if there's a path (simplified: check direct edge)
                for edge in self.graph_data.edges:
                    if (edge.source_id == nid1 and edge.target_id == nid2) or \
                       (edge.source_id == nid2 and edge.target_id == nid1):
                        connected_pairs += 1
                        break

        connectivity = connected_pairs / total_pairs if total_pairs > 0 else 0.0

        # Average coupling
        all_deps = self.get_all_dependencies()
        if all_deps:
            avg_coupling = sum(d["coupling"] for d in all_deps.values()) / len(all_deps)
        else:
            avg_coupling = 0.0

        # Average cohesion
        file_paths = list(self._file_nodes.keys())
        if file_paths:
            avg_cohesion = sum(self.get_cohesion(f) for f in file_paths) / len(file_paths)
        else:
            avg_cohesion = 0.0

        return {
            "density": density,
            "avg_degree": avg_degree,
            "connectivity": connectivity,
            "avg_coupling": avg_coupling,
            "avg_cohesion": avg_cohesion,
        }
