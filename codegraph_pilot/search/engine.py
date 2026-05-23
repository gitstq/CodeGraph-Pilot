"""Search engine for the code knowledge graph."""

import logging
from typing import Any, Dict, List, Optional

from codegraph_pilot.graph.models import CodeNode, GraphData

logger = logging.getLogger(__name__)


class SearchEngine:
    """Search engine with keyword and fuzzy matching capabilities.

    Provides search across node names, file paths, and node types,
    with relevance scoring and result ranking.
    """

    def __init__(self, graph_data: GraphData) -> None:
        """Initialize the search engine.

        Args:
            graph_data: The graph data to search within.
        """
        self.graph_data = graph_data

    def search(
        self,
        query: str,
        node_type: Optional[str] = None,
        limit: int = 20,
    ) -> List[Dict[str, Any]]:
        """Search for nodes matching the query.

        Performs keyword matching with fuzzy search fallback. Results
        are ranked by relevance score.

        Args:
            query: The search query string.
            node_type: Optional node type filter.
            limit: Maximum number of results to return.

        Returns:
            A list of result dictionaries with 'node' and 'score' keys.
        """
        query_lower = query.lower().strip()
        if not query_lower and not node_type:
            return []

        results: List[Dict[str, Any]] = []

        for node in self.graph_data.nodes.values():
            if node_type and node.node_type != node_type:
                continue

            score = self._calculate_relevance(node, query_lower)
            if score > 0:
                results.append({"node": node, "score": score})

        # Sort by score descending
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:limit]

    def _calculate_relevance(self, node: CodeNode, query: str) -> float:
        """Calculate the relevance score of a node against a query.

        Uses exact match, substring match, and fuzzy match with
        decreasing weights.

        Args:
            node: The node to score.
            query: The lowercased query string.

        Returns:
            A relevance score between 0.0 and 1.0.
        """
        score = 0.0
        name_lower = node.name.lower()
        file_lower = node.file.lower()

        # Exact name match (highest score)
        if name_lower == query:
            return 1.0

        # Name starts with query
        if name_lower.startswith(query):
            score += 0.8

        # Query is a substring of name
        if query in name_lower:
            score += 0.6

        # File path match
        if query in file_lower:
            score += 0.4

        # Fuzzy match on name
        fuzzy_score = self._levenshtein_similarity(name_lower, query)
        if fuzzy_score > 0.5:
            score += fuzzy_score * 0.3

        # Type match bonus
        if node.node_type.lower() == query:
            score += 0.5

        # Metadata match
        for key, value in node.metadata.items():
            if isinstance(value, str) and query in value.lower():
                score += 0.2
                break

        return min(score, 1.0)

    @staticmethod
    def _levenshtein_distance(s1: str, s2: str) -> int:
        """Calculate the Levenshtein distance between two strings.

        Implements the Wagner-Fischer algorithm for edit distance calculation.

        Args:
            s1: First string.
            s2: Second string.

        Returns:
            The edit distance (number of insertions, deletions, substitutions).
        """
        if len(s1) < len(s2):
            return SearchEngine._levenshtein_distance(s2, s1)

        if len(s2) == 0:
            return len(s1)

        prev_row = list(range(len(s2) + 1))
        for i, c1 in enumerate(s1):
            curr_row = [i + 1]
            for j, c2 in enumerate(s2):
                insertions = prev_row[j + 1] + 1
                deletions = curr_row[j] + 1
                substitutions = prev_row[j] + (c1 != c2)
                curr_row.append(min(insertions, deletions, substitutions))
            prev_row = curr_row

        return prev_row[-1]

    @classmethod
    def _levenshtein_similarity(cls, s1: str, s2: str) -> float:
        """Calculate similarity ratio based on Levenshtein distance.

        Args:
            s1: First string.
            s2: Second string.

        Returns:
            A similarity score between 0.0 and 1.0.
        """
        if not s1 or not s2:
            return 0.0
        max_len = max(len(s1), len(s2))
        distance = cls._levenshtein_distance(s1, s2)
        return 1.0 - (distance / max_len)

    def search_by_file(self, file_path: str) -> List[CodeNode]:
        """Search for all nodes in a specific file.

        Args:
            file_path: The file path to search for.

        Returns:
            A list of CodeNode objects in the file.
        """
        file_lower = file_path.lower()
        return [
            node for node in self.graph_data.nodes.values()
            if file_lower in node.file.lower()
        ]

    def search_by_type(self, node_type: str) -> List[CodeNode]:
        """Search for all nodes of a specific type.

        Args:
            node_type: The node type to filter by.

        Returns:
            A list of CodeNode objects of the specified type.
        """
        return [
            node for node in self.graph_data.nodes.values()
            if node.node_type == node_type
        ]
