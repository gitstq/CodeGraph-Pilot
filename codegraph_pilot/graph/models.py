"""Data models for the code knowledge graph."""

import json
import uuid
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class CodeNode:
    """Represents a node in the code knowledge graph.

    A node can be a function, class, module, or variable extracted from
    source code.

    Attributes:
        id: Unique identifier for the node.
        name: Name of the code element.
        node_type: Type of the element (function/class/module/variable).
        file: File path where the element is defined.
        line_start: Starting line number.
        line_end: Ending line number.
        language: Programming language.
        metadata: Additional metadata about the element.
    """

    id: str = ""
    name: str = ""
    node_type: str = "module"  # function, class, module, variable
    file: str = ""
    line_start: int = 0
    line_end: int = 0
    language: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        """Generate a unique ID if not provided."""
        if not self.id:
            self.id = str(uuid.uuid4())[:12]

    def to_dict(self) -> Dict[str, Any]:
        """Convert the node to a dictionary for serialization.

        Returns:
            A dictionary representation of the node.
        """
        return {
            "id": self.id,
            "name": self.name,
            "node_type": self.node_type,
            "file": self.file,
            "line_start": self.line_start,
            "line_end": self.line_end,
            "language": self.language,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "CodeNode":
        """Create a CodeNode from a dictionary.

        Args:
            data: A dictionary with node data.

        Returns:
            A CodeNode instance.
        """
        return cls(
            id=data.get("id", ""),
            name=data.get("name", ""),
            node_type=data.get("node_type", "module"),
            file=data.get("file", ""),
            line_start=data.get("line_start", 0),
            line_end=data.get("line_end", 0),
            language=data.get("language", ""),
            metadata=data.get("metadata", {}),
        )

    def __hash__(self) -> int:
        """Return hash based on node ID."""
        return hash(self.id)

    def __eq__(self, other: object) -> bool:
        """Check equality based on node ID."""
        if not isinstance(other, CodeNode):
            return NotImplemented
        return self.id == other.id


@dataclass
class CodeEdge:
    """Represents an edge in the code knowledge graph.

    An edge represents a relationship between two code elements, such as
    imports, function calls, containment, or inheritance.

    Attributes:
        source_id: ID of the source node.
        target_id: ID of the target node.
        edge_type: Type of relationship (imports/calls/contains/inherits).
        weight: Weight of the relationship (default 1).
        metadata: Additional metadata about the edge.
    """

    source_id: str = ""
    target_id: str = ""
    edge_type: str = "calls"  # imports, calls, contains, inherits
    weight: float = 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert the edge to a dictionary for serialization.

        Returns:
            A dictionary representation of the edge.
        """
        return {
            "source_id": self.source_id,
            "target_id": self.target_id,
            "edge_type": self.edge_type,
            "weight": self.weight,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "CodeEdge":
        """Create a CodeEdge from a dictionary.

        Args:
            data: A dictionary with edge data.

        Returns:
            A CodeEdge instance.
        """
        return cls(
            source_id=data.get("source_id", ""),
            target_id=data.get("target_id", ""),
            edge_type=data.get("edge_type", "calls"),
            weight=data.get("weight", 1.0),
            metadata=data.get("metadata", {}),
        )

    def __hash__(self) -> int:
        """Return hash based on source, target, and type."""
        return hash((self.source_id, self.target_id, self.edge_type))

    def __eq__(self, other: object) -> bool:
        """Check equality based on source, target, and type."""
        if not isinstance(other, CodeEdge):
            return NotImplemented
        return (
            self.source_id == other.source_id
            and self.target_id == other.target_id
            and self.edge_type == other.edge_type
        )


@dataclass
class GraphData:
    """Container for the complete code knowledge graph data.

    Attributes:
        nodes: Dictionary mapping node IDs to CodeNode objects.
        edges: List of CodeEdge objects.
        metadata: Additional metadata about the graph.
    """

    nodes: Dict[str, CodeNode] = field(default_factory=dict)
    edges: List[CodeEdge] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def add_node(self, node: CodeNode) -> None:
        """Add a node to the graph.

        Args:
            node: The CodeNode to add.
        """
        self.nodes[node.id] = node

    def add_edge(self, edge: CodeEdge) -> None:
        """Add an edge to the graph.

        Args:
            edge: The CodeEdge to add.
        """
        self.edges.append(edge)

    def get_node(self, node_id: str) -> Optional[CodeNode]:
        """Get a node by its ID.

        Args:
            node_id: The node ID to look up.

        Returns:
            The CodeNode if found, None otherwise.
        """
        return self.nodes.get(node_id)

    def remove_node(self, node_id: str) -> None:
        """Remove a node and all its connected edges.

        Args:
            node_id: The node ID to remove.
        """
        self.nodes.pop(node_id, None)
        self.edges = [
            e for e in self.edges
            if e.source_id != node_id and e.target_id != node_id
        ]

    def to_dict(self) -> Dict[str, Any]:
        """Convert the graph data to a dictionary for serialization.

        Returns:
            A dictionary representation of the graph data.
        """
        return {
            "metadata": self.metadata,
            "nodes": {nid: node.to_dict() for nid, node in self.nodes.items()},
            "edges": [edge.to_dict() for edge in self.edges],
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "GraphData":
        """Create GraphData from a dictionary.

        Args:
            data: A dictionary with graph data.

        Returns:
            A GraphData instance.
        """
        graph = cls(metadata=data.get("metadata", {}))
        for nid, node_data in data.get("nodes", {}).items():
            graph.nodes[nid] = CodeNode.from_dict(node_data)
        for edge_data in data.get("edges", []):
            graph.edges.append(CodeEdge.from_dict(edge_data))
        return graph

    def to_json(self) -> str:
        """Serialize the graph data to a JSON string.

        Returns:
            A JSON string representation of the graph data.
        """
        return json.dumps(self.to_dict(), indent=2, ensure_ascii=False)

    @classmethod
    def from_json(cls, json_str: str) -> "GraphData":
        """Deserialize graph data from a JSON string.

        Args:
            json_str: A JSON string containing graph data.

        Returns:
            A GraphData instance.
        """
        data = json.loads(json_str)
        return cls.from_dict(data)
