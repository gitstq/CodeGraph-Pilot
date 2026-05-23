"""Markdown exporter for the code knowledge graph."""

from collections import defaultdict
from typing import TYPE_CHECKING, Any, Dict, List

if TYPE_CHECKING:
    from codegraph_pilot.graph.models import GraphData


class MarkdownExporter:
    """Exports the code knowledge graph to Markdown format.

    Produces a structured Markdown document with summary tables,
    dependency lists, and statistics.
    """

    def __init__(self, graph_data: "GraphData") -> None:
        """Initialize the Markdown exporter.

        Args:
            graph_data: The graph data to export.
        """
        self.graph_data = graph_data

    def export(self) -> str:
        """Export the graph data to a Markdown string.

        Returns:
            A formatted Markdown string containing the graph summary.
        """
        sections: List[str] = []

        sections.append("# CodeGraph-Pilot Report\n")
        sections.append(self._build_summary())
        sections.append(self._build_statistics())
        sections.append(self._build_node_tables())
        sections.append(self._build_dependency_list())
        sections.append(self._build_edge_table())

        return "\n".join(sections)

    def _build_summary(self) -> str:
        """Build the summary section.

        Returns:
            A Markdown string with the graph summary.
        """
        total_nodes = len(self.graph_data.nodes)
        total_edges = len(self.graph_data.edges)
        files = set(node.file for node in self.graph_data.nodes.values() if node.file)
        languages = set(node.language for node in self.graph_data.nodes.values() if node.language)

        lines = [
            "## Summary\n",
            f"- **Total Nodes:** {total_nodes}",
            f"- **Total Edges:** {total_edges}",
            f"- **Total Files:** {len(files)}",
            f"- **Languages:** {', '.join(sorted(languages)) if languages else 'N/A'}",
            "",
        ]
        return "\n".join(lines)

    def _build_statistics(self) -> str:
        """Build the statistics section.

        Returns:
            A Markdown string with node and edge type breakdowns.
        """
        node_types: Dict[str, int] = defaultdict(int)
        edge_types: Dict[str, int] = defaultdict(int)
        languages: Dict[str, int] = defaultdict(int)

        for node in self.graph_data.nodes.values():
            node_types[node.node_type] += 1
            if node.language:
                languages[node.language] += 1

        for edge in self.graph_data.edges:
            edge_types[edge.edge_type] += 1

        lines = ["## Statistics\n"]

        if node_types:
            lines.append("### Node Types\n")
            lines.append("| Type | Count |")
            lines.append("|------|-------|")
            for ntype, count in sorted(node_types.items()):
                lines.append(f"| {ntype} | {count} |")
            lines.append("")

        if edge_types:
            lines.append("### Edge Types\n")
            lines.append("| Type | Count |")
            lines.append("|------|-------|")
            for etype, count in sorted(edge_types.items()):
                lines.append(f"| {etype} | {count} |")
            lines.append("")

        if languages:
            lines.append("### Languages\n")
            lines.append("| Language | Nodes |")
            lines.append("|----------|-------|")
            for lang, count in sorted(languages.items()):
                lines.append(f"| {lang} | {count} |")
            lines.append("")

        return "\n".join(lines)

    def _build_node_tables(self) -> str:
        """Build node detail tables grouped by type.

        Returns:
            A Markdown string with node tables.
        """
        by_type: Dict[str, List[Any]] = defaultdict(list)
        for node in self.graph_data.nodes.values():
            by_type[node.node_type].append(node)

        lines = ["## Nodes\n"]

        for ntype in sorted(by_type.keys()):
            nodes = by_type[ntype]
            lines.append(f"### {ntype.capitalize()}s ({len(nodes)})\n")
            lines.append("| Name | File | Lines | Language |")
            lines.append("|------|------|-------|----------|")
            for node in nodes[:50]:  # Limit to 50 per type
                file_name = node.file.split("/")[-1] if node.file else "N/A"
                lines.append(f"| `{node.name}` | {file_name} | {node.line_start}-{node.line_end} | {node.language or 'N/A'} |")
            if len(nodes) > 50:
                lines.append(f"| ... and {len(nodes) - 50} more | | | |")
            lines.append("")

        return "\n".join(lines)

    def _build_dependency_list(self) -> str:
        """Build the dependency list section.

        Returns:
            A Markdown string with dependency information.
        """
        imports = [
            edge for edge in self.graph_data.edges
            if edge.edge_type == "imports"
        ]

        if not imports:
            return ""

        lines = ["## Dependencies\n"]
        lines.append("| Source | Target |")
        lines.append("|--------|--------|")

        for edge in imports[:100]:
            source = self.graph_data.nodes.get(edge.source_id)
            target = self.graph_data.nodes.get(edge.target_id)
            src_name = source.name if source else edge.source_id
            tgt_name = target.name if target else edge.target_id
            lines.append(f"| `{src_name}` | `{tgt_name}` |")

        if len(imports) > 100:
            lines.append(f"| ... and {len(imports) - 100} more | |")

        lines.append("")
        return "\n".join(lines)

    def _build_edge_table(self) -> str:
        """Build the edge detail table.

        Returns:
            A Markdown string with edge information.
        """
        calls = [
            edge for edge in self.graph_data.edges
            if edge.edge_type == "calls"
        ]

        if not calls:
            return ""

        lines = ["## Call Graph\n"]
        lines.append("| Caller | Callee | Weight |")
        lines.append("|--------|--------|--------|")

        for edge in calls[:100]:
            source = self.graph_data.nodes.get(edge.source_id)
            target = self.graph_data.nodes.get(edge.target_id)
            src_name = source.name if source else edge.source_id
            tgt_name = target.name if target else edge.target_id
            lines.append(f"| `{src_name}` | `{tgt_name}` | {edge.weight:.0f} |")

        if len(calls) > 100:
            lines.append(f"| ... and {len(calls) - 100} more | | |")

        lines.append("")
        return "\n".join(lines)
