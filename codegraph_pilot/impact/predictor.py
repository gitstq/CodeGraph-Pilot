"""Change impact predictor for CodeGraph-Pilot."""

import logging
from collections import defaultdict, deque
from typing import Any, Dict, List, Optional, Set

from codegraph_pilot.graph.models import CodeNode, GraphData

logger = logging.getLogger(__name__)


class ImpactPredictor:
    """Predicts the impact of code changes across the codebase.

    Given a changed file or function, this predictor finds all direct and
    transitive dependents, calculates impact radius, and generates ranked
    impact reports.
    """

    def __init__(self, graph_data: GraphData) -> None:
        """Initialize the impact predictor.

        Args:
            graph_data: The graph data to analyze.
        """
        self.graph_data = graph_data
        self._reverse_adj: Dict[str, List[str]] = defaultdict(list)
        self._build_reverse_adjacency()

    def _build_reverse_adjacency(self) -> None:
        """Build a reverse adjacency list (who depends on whom)."""
        for edge in self.graph_data.edges:
            if edge.edge_type in ("imports", "calls"):
                self._reverse_adj[edge.target_id].append(edge.source_id)

    def predict_impact(
        self,
        target: str,
        max_depth: int = 3,
    ) -> Dict[str, Any]:
        """Predict the impact of changing a file or function.

        Args:
            target: The file path or function name to analyze.
            max_depth: Maximum depth for transitive dependency analysis.

        Returns:
            An impact report dictionary with affected nodes and metrics.
        """
        # Find the target node(s)
        target_nodes = self._find_target_nodes(target)
        if not target_nodes:
            return {
                "target": target,
                "affected_nodes": [],
                "direct_count": 0,
                "indirect_count": 0,
                "total_affected": 0,
                "impact_radius": 0,
            }

        # BFS to find all affected nodes
        visited: Dict[str, int] = {}  # node_id -> depth
        queue: deque = deque()

        for node_id in target_nodes:
            visited[node_id] = 0
            queue.append((node_id, 0))

        while queue:
            current_id, depth = queue.popleft()
            if depth >= max_depth:
                continue

            for dependent_id in self._reverse_adj.get(current_id, []):
                if dependent_id not in visited:
                    visited[dependent_id] = depth + 1
                    queue.append((dependent_id, depth + 1))

        # Build affected nodes list
        affected: List[Dict[str, Any]] = []
        direct_count = 0
        indirect_count = 0

        for node_id, depth in visited.items():
            if node_id in target_nodes:
                continue

            node = self.graph_data.nodes.get(node_id)
            if node is None:
                continue

            if depth == 1:
                direct_count += 1
                severity = "HIGH"
            elif depth == 2:
                indirect_count += 1
                severity = "MEDIUM"
            else:
                indirect_count += 1
                severity = "LOW"

            affected.append({
                "node": node,
                "depth": depth,
                "severity": severity,
            })

        # Sort by severity and depth
        severity_order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
        affected.sort(key=lambda x: (severity_order.get(x["severity"], 3), x["depth"]))

        impact_radius = max((d for _, d in visited.items()), default=0)

        return {
            "target": target,
            "affected_nodes": affected,
            "direct_count": direct_count,
            "indirect_count": indirect_count,
            "total_affected": direct_count + indirect_count,
            "impact_radius": impact_radius,
        }

    def _find_target_nodes(self, target: str) -> List[str]:
        """Find node IDs matching the target string.

        Args:
            target: A file path or function name.

        Returns:
            A list of matching node IDs.
        """
        target_lower = target.lower()
        matches: List[str] = []

        # Try exact file match first
        for node_id, node in self.graph_data.nodes.items():
            if node.file and node.file.lower() == target_lower:
                matches.append(node_id)

        if matches:
            return matches

        # Try file substring match
        for node_id, node in self.graph_data.nodes.items():
            if node.file and target_lower in node.file.lower():
                matches.append(node_id)

        if matches:
            return matches

        # Try name match
        for node_id, node in self.graph_data.nodes.items():
            if node.name.lower() == target_lower:
                matches.append(node_id)

        if matches:
            return matches

        # Try name substring match
        for node_id, node in self.graph_data.nodes.items():
            if target_lower in node.name.lower():
                matches.append(node_id)

        return matches

    def predict_multi_impact(
        self,
        targets: List[str],
        max_depth: int = 3,
    ) -> Dict[str, Any]:
        """Predict the combined impact of changing multiple files/functions.

        Args:
            targets: A list of file paths or function names.
            max_depth: Maximum depth for transitive dependency analysis.

        Returns:
            A combined impact report dictionary.
        """
        all_affected: Dict[str, Dict[str, Any]] = {}

        for target in targets:
            report = self.predict_impact(target, max_depth)
            for item in report["affected_nodes"]:
                node_id = item["node"].id
                if node_id in all_affected:
                    all_affected[node_id]["depth"] = min(
                        all_affected[node_id]["depth"], item["depth"]
                    )
                    # Upgrade severity
                    severity_order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
                    if severity_order.get(item["severity"], 3) < severity_order.get(
                        all_affected[node_id]["severity"], 3
                    ):
                        all_affected[node_id]["severity"] = item["severity"]
                else:
                    all_affected[node_id] = item

        affected_list = sorted(
            all_affected.values(),
            key=lambda x: ({"HIGH": 0, "MEDIUM": 1, "LOW": 2}.get(x["severity"], 3), x["depth"]),
        )

        return {
            "targets": targets,
            "affected_nodes": affected_list,
            "total_affected": len(affected_list),
            "impact_radius": max((a["depth"] for a in affected_list), default=0),
        }
