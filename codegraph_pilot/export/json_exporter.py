"""JSON exporter for the code knowledge graph."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from codegraph_pilot.graph.models import GraphData


class JsonExporter:
    """Exports the code knowledge graph to JSON format.

    Produces a complete JSON representation of all nodes, edges,
    and metadata in the graph.
    """

    def __init__(self, graph_data: "GraphData") -> None:
        """Initialize the JSON exporter.

        Args:
            graph_data: The graph data to export.
        """
        self.graph_data = graph_data

    def export(self) -> str:
        """Export the graph data to a JSON string.

        Returns:
            A formatted JSON string containing the complete graph data.
        """
        return self.graph_data.to_json()
