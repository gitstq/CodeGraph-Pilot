"""Knowledge graph engine for CodeGraph-Pilot."""

import json
import logging
import os
from collections import defaultdict, deque
from typing import Any, Dict, List, Optional, Set, Tuple

from codegraph_pilot.graph.models import CodeEdge, CodeNode, GraphData
from codegraph_pilot.parser.base import ParseResult

logger = logging.getLogger(__name__)


class GraphEngine:
    """Engine for building and querying the code knowledge graph.

    Provides methods for adding parse results, querying nodes and edges,
    finding paths, detecting cycles, and computing graph statistics.
    """

    def __init__(self, graph_data: Optional[GraphData] = None) -> None:
        """Initialize the graph engine.

        Args:
            graph_data: Optional GraphData instance. Creates a new one if None.
        """
        self.graph_data = graph_data or GraphData()
        self._adjacency: Dict[str, List[str]] = defaultdict(list)
        self._reverse_adjacency: Dict[str, List[str]] = defaultdict(list)
        self._build_adjacency()

    def _build_adjacency(self) -> None:
        """Build adjacency lists from the current edge set."""
        self._adjacency = defaultdict(list)
        self._reverse_adjacency = defaultdict(list)
        for edge in self.graph_data.edges:
            self._adjacency[edge.source_id].append(edge.target_id)
            self._reverse_adjacency[edge.target_id].append(edge.source_id)

    def add_parse_result(self, result: ParseResult) -> None:
        """Add a parse result to the graph.

        Creates nodes for functions, classes, imports, and variables,
        and creates edges for calls, imports, and containment relationships.

        Args:
            result: The ParseResult from a language parser.
        """
        file_node = self._get_or_create_file_node(result)

        # Add import nodes and edges
        for imp in result.imports:
            imp_name = imp.get("name", imp.get("module", ""))
            if not imp_name:
                continue
            imp_node = self._get_or_create_node(
                name=imp_name,
                node_type="module",
                file=result.file_path,
                language=result.language,
                metadata=imp,
            )
            self._add_edge(file_node.id, imp_node.id, "imports", metadata={"line": imp.get("line", 0)})

        # Add class nodes and edges
        for cls in result.classes:
            cls_node = self._get_or_create_node(
                name=cls["name"],
                node_type="class",
                file=result.file_path,
                line_start=cls.get("line", 0),
                line_end=cls.get("line_end", 0),
                language=result.language,
                metadata=cls,
            )
            self._add_edge(file_node.id, cls_node.id, "contains")

            # Inheritance edges
            for base in cls.get("bases", []):
                base_node = self._get_or_create_node(
                    name=base,
                    node_type="class",
                    file=result.file_path,
                    language=result.language,
                )
                self._add_edge(cls_node.id, base_node.id, "inherits")

        # Add function nodes and edges
        for func in result.functions:
            func_node = self._get_or_create_node(
                name=func["name"],
                node_type="function",
                file=result.file_path,
                line_start=func.get("line", 0),
                line_end=func.get("line_end", 0),
                language=result.language,
                metadata=func,
            )
            self._add_edge(file_node.id, func_node.id, "contains")

            # If function is a method (has class_name), add containment from class
            class_name = func.get("class_name") or func.get("impl_for")
            if class_name:
                class_node = self._find_node_by_name(class_name, result.file_path)
                if class_node:
                    self._add_edge(class_node.id, func_node.id, "contains")

        # Add variable nodes
        for var in result.variables:
            var_node = self._get_or_create_node(
                name=var["name"],
                node_type="variable",
                file=result.file_path,
                line_start=var.get("line", 0),
                line_end=var.get("line_end", 0),
                language=result.language,
                metadata=var,
            )
            self._add_edge(file_node.id, var_node.id, "contains")

        # Add call edges
        for call in result.calls:
            caller_name = call.get("caller", "")
            callee_name = call.get("callee", "")
            if not caller_name or not callee_name:
                continue

            caller_node = self._find_node_by_name(caller_name, result.file_path)
            callee_node = self._find_node_by_name(callee_name)

            if caller_node and callee_node:
                self._add_edge(
                    caller_node.id,
                    callee_node.id,
                    "calls",
                    metadata={"line": call.get("line", 0)},
                )

        self._build_adjacency()

    def _get_or_create_file_node(self, result: ParseResult) -> CodeNode:
        """Get or create a module node for a file.

        Args:
            result: The ParseResult for the file.

        Returns:
            The file's module CodeNode.
        """
        file_name = os.path.basename(result.file_path)
        node = self._find_node_by_name(file_name, result.file_path)
        if node is None:
            node = CodeNode(
                name=file_name,
                node_type="module",
                file=result.file_path,
                language=result.language,
                metadata={"full_path": result.file_path},
            )
            self.graph_data.add_node(node)
        return node

    def _get_or_create_node(
        self,
        name: str,
        node_type: str,
        file: str = "",
        line_start: int = 0,
        line_end: int = 0,
        language: str = "",
        metadata: Optional[Dict] = None,
    ) -> CodeNode:
        """Get or create a node in the graph.

        Args:
            name: Node name.
            node_type: Type of the node.
            file: File path.
            line_start: Starting line number.
            line_end: Ending line number.
            language: Programming language.
            metadata: Additional metadata.

        Returns:
            The existing or newly created CodeNode.
        """
        node = self._find_node_by_name(name, file)
        if node is None:
            node = CodeNode(
                name=name,
                node_type=node_type,
                file=file,
                line_start=line_start,
                line_end=line_end,
                language=language,
                metadata=metadata or {},
            )
            self.graph_data.add_node(node)
        return node

    def _find_node_by_name(self, name: str, file: str = "") -> Optional[CodeNode]:
        """Find a node by name and optionally by file.

        Args:
            name: The node name to search for.
            file: Optional file path to narrow the search.

        Returns:
            The matching CodeNode, or None if not found.
        """
        # First try exact match with file
        if file:
            for node in self.graph_data.nodes.values():
                if node.name == name and node.file == file:
                    return node

        # Then try exact match without file
        for node in self.graph_data.nodes.values():
            if node.name == name:
                return node

        # Try matching short name (e.g., "ClassName.method" -> "method")
        short_name = name.split(".")[-1] if "." in name else name
        for node in self.graph_data.nodes.values():
            if node.name == short_name:
                return node

        return None

    def _add_edge(
        self,
        source_id: str,
        target_id: str,
        edge_type: str,
        weight: float = 1.0,
        metadata: Optional[Dict] = None,
    ) -> None:
        """Add an edge to the graph, avoiding duplicates.

        Args:
            source_id: Source node ID.
            target_id: Target node ID.
            edge_type: Type of the edge.
            weight: Edge weight.
            metadata: Additional metadata.
        """
        # Check for duplicate
        for edge in self.graph_data.edges:
            if (
                edge.source_id == source_id
                and edge.target_id == target_id
                and edge.edge_type == edge_type
            ):
                edge.weight += weight
                return

        edge = CodeEdge(
            source_id=source_id,
            target_id=target_id,
            edge_type=edge_type,
            weight=weight,
            metadata=metadata or {},
        )
        self.graph_data.add_edge(edge)

    def find_node(self, node_id: str) -> Optional[CodeNode]:
        """Find a node by its ID.

        Args:
            node_id: The node ID.

        Returns:
            The CodeNode if found, None otherwise.
        """
        return self.graph_data.get_node(node_id)

    def find_nodes_by_name(self, name: str) -> List[CodeNode]:
        """Find all nodes matching a name (case-insensitive substring match).

        Args:
            name: The name to search for.

        Returns:
            A list of matching CodeNode objects.
        """
        name_lower = name.lower()
        return [
            node for node in self.graph_data.nodes.values()
            if name_lower in node.name.lower()
        ]

    def find_nodes_by_type(self, node_type: str) -> List[CodeNode]:
        """Find all nodes of a specific type.

        Args:
            node_type: The node type to filter by.

        Returns:
            A list of matching CodeNode objects.
        """
        return [
            node for node in self.graph_data.nodes.values()
            if node.node_type == node_type
        ]

    def find_nodes_by_file(self, file_path: str) -> List[CodeNode]:
        """Find all nodes belonging to a specific file.

        Args:
            file_path: The file path to filter by.

        Returns:
            A list of matching CodeNode objects.
        """
        return [
            node for node in self.graph_data.nodes.values()
            if node.file == file_path
        ]

    def find_neighbors(self, node_id: str, edge_type: Optional[str] = None) -> List[CodeNode]:
        """Find all neighboring nodes of a given node.

        Args:
            node_id: The node ID.
            edge_type: Optional edge type to filter by.

        Returns:
            A list of neighboring CodeNode objects.
        """
        neighbor_ids = self._adjacency.get(node_id, [])
        if edge_type:
            neighbor_ids = [
                edge.target_id for edge in self.graph_data.edges
                if edge.source_id == node_id and edge.edge_type == edge_type
            ]
        return [
            self.graph_data.nodes[nid]
            for nid in neighbor_ids
            if nid in self.graph_data.nodes
        ]

    def find_incoming(self, node_id: str, edge_type: Optional[str] = None) -> List[CodeNode]:
        """Find all nodes that have edges pointing to the given node.

        Args:
            node_id: The node ID.
            edge_type: Optional edge type to filter by.

        Returns:
            A list of CodeNode objects that point to the given node.
        """
        source_ids = self._reverse_adjacency.get(node_id, [])
        if edge_type:
            source_ids = [
                edge.source_id for edge in self.graph_data.edges
                if edge.target_id == node_id and edge.edge_type == edge_type
            ]
        return [
            self.graph_data.nodes[sid]
            for sid in source_ids
            if sid in self.graph_data.nodes
        ]

    def find_path(self, start_id: str, end_id: str) -> Optional[List[str]]:
        """Find the shortest path between two nodes using BFS.

        Args:
            start_id: The starting node ID.
            end_id: The target node ID.

        Returns:
            A list of node IDs representing the path, or None if no path exists.
        """
        if start_id not in self.graph_data.nodes or end_id not in self.graph_data.nodes:
            return None
        if start_id == end_id:
            return [start_id]

        visited: Set[str] = {start_id}
        queue: deque = deque([(start_id, [start_id])])

        while queue:
            current, path = queue.popleft()
            for neighbor_id in self._adjacency.get(current, []):
                if neighbor_id == end_id:
                    return path + [neighbor_id]
                if neighbor_id not in visited:
                    visited.add(neighbor_id)
                    queue.append((neighbor_id, path + [neighbor_id]))

        return None

    def find_cycles(self) -> List[List[str]]:
        """Find all cycles in the graph using DFS.

        Returns:
            A list of cycles, where each cycle is a list of node IDs.
        """
        cycles: List[List[str]] = []
        visited: Set[str] = set()
        rec_stack: Set[str] = set()
        path: List[str] = []

        def dfs(node_id: str) -> None:
            """Depth-first search for cycle detection."""
            visited.add(node_id)
            rec_stack.add(node_id)
            path.append(node_id)

            for neighbor_id in self._adjacency.get(node_id, []):
                if neighbor_id not in visited:
                    dfs(neighbor_id)
                elif neighbor_id in rec_stack:
                    cycle_start = path.index(neighbor_id)
                    cycle = path[cycle_start:] + [neighbor_id]
                    cycles.append(cycle)

            path.pop()
            rec_stack.remove(node_id)

        for node_id in list(self.graph_data.nodes.keys()):
            if node_id not in visited:
                dfs(node_id)

        return cycles

    def get_stats(self) -> Dict[str, Any]:
        """Compute statistics about the graph.

        Returns:
            A dictionary with graph statistics.
        """
        total_nodes = len(self.graph_data.nodes)
        total_edges = len(self.graph_data.edges)

        node_types: Dict[str, int] = defaultdict(int)
        languages: Dict[str, int] = defaultdict(int)
        edge_types: Dict[str, int] = defaultdict(int)
        files: Set[str] = set()

        for node in self.graph_data.nodes.values():
            node_types[node.node_type] += 1
            if node.language:
                languages[node.language] += 1
            if node.file:
                files.add(node.file)

        for edge in self.graph_data.edges:
            edge_types[edge.edge_type] += 1

        return {
            "total_nodes": total_nodes,
            "total_edges": total_edges,
            "total_files": len(files),
            "node_types": dict(node_types),
            "edge_types": dict(edge_types),
            "languages": list(languages.keys()),
            "language_counts": dict(languages),
        }

    def save(self, file_path: str) -> None:
        """Save the graph data to a JSON file.

        Args:
            file_path: The output file path.
        """
        os.makedirs(os.path.dirname(file_path) or ".", exist_ok=True)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(self.graph_data.to_json())
        logger.info("Graph saved to %s", file_path)

    @classmethod
    def load(cls, file_path: str) -> "GraphEngine":
        """Load graph data from a JSON file.

        Args:
            file_path: The input file path.

        Returns:
            A GraphEngine instance with the loaded data.
        """
        with open(file_path, "r", encoding="utf-8") as f:
            json_str = f.read()
        graph_data = GraphData.from_json(json_str)
        logger.info("Graph loaded from %s (%d nodes, %d edges)",
                     file_path, len(graph_data.nodes), len(graph_data.edges))
        return cls(graph_data)
