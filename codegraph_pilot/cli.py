"""CLI argument parser and command dispatcher for CodeGraph-Pilot."""

import argparse
import logging
import os
import sys
from typing import List, Optional

from codegraph_pilot import __version__

logger = logging.getLogger(__name__)


def build_parser() -> argparse.ArgumentParser:
    """Build and return the argument parser for CodeGraph-Pilot CLI.

    Returns:
        argparse.ArgumentParser: The configured argument parser.
    """
    parser = argparse.ArgumentParser(
        prog="codegraph-pilot",
        description="CodeGraph-Pilot - A lightweight code knowledge graph construction and navigation engine.",
        epilog="Example: codegraph-pilot scan ./my_project --depth 3",
    )
    parser.add_argument("-v", "--version", action="version", version=f"%(prog)s {__version__}")

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # scan command
    scan_parser = subparsers.add_parser("scan", help="Scan a codebase and build knowledge graph")
    scan_parser.add_argument("path", nargs="?", default=".", help="Path to the codebase directory")
    scan_parser.add_argument("--depth", type=int, default=-1, help="Maximum directory scan depth (-1 for unlimited)")
    scan_parser.add_argument("--exclude", nargs="*", default=[], help="Directory/file patterns to exclude")
    scan_parser.add_argument("--output", "-o", default=None, help="Output file path for graph data (JSON)")
    scan_parser.add_argument("--languages", nargs="*", default=None, help="Languages to include (e.g. python js go)")

    # search command
    search_parser = subparsers.add_parser("search", help="Search the knowledge graph")
    search_parser.add_argument("query", help="Search query string")
    search_parser.add_argument("--graph-file", "-g", default=".codegraph/graph.json", help="Path to graph data file")
    search_parser.add_argument("--limit", type=int, default=20, help="Maximum number of results")
    search_parser.add_argument("--type", dest="node_type", default=None, help="Filter by node type (function/class/module/variable)")

    # impact command
    impact_parser = subparsers.add_parser("impact", help="Predict change impact for a file")
    impact_parser.add_argument("file", help="File path to analyze impact for")
    impact_parser.add_argument("--graph-file", "-g", default=".codegraph/graph.json", help="Path to graph data file")
    impact_parser.add_argument("--depth", type=int, default=3, help="Maximum impact analysis depth")

    # dashboard command
    dashboard_parser = subparsers.add_parser("dashboard", help="Launch TUI interactive dashboard")
    dashboard_parser.add_argument("--graph-file", "-g", default=".codegraph/graph.json", help="Path to graph data file")

    # export command
    export_parser = subparsers.add_parser("export", help="Export knowledge graph to various formats")
    export_parser.add_argument("format", choices=["json", "markdown", "html"], help="Export format")
    export_parser.add_argument("--output", "-o", default=None, help="Output file path")
    export_parser.add_argument("--graph-file", "-g", default=".codegraph/graph.json", help="Path to graph data file")

    # stats command
    stats_parser = subparsers.add_parser("stats", help="Show statistics about the codebase")
    stats_parser.add_argument("path", nargs="?", default=".", help="Path to the codebase directory")
    stats_parser.add_argument("--graph-file", "-g", default=".codegraph/graph.json", help="Path to graph data file")

    return parser


def cmd_scan(args: argparse.Namespace) -> int:
    """Execute the scan command: scan a codebase and build the knowledge graph.

    Args:
        args: Parsed command-line arguments.

    Returns:
        int: Exit code (0 for success, 1 for error).
    """
    from codegraph_pilot.utils.file_scanner import FileScanner
    from codegraph_pilot.graph.engine import GraphEngine
    from codegraph_pilot.graph.models import GraphData
    from codegraph_pilot.parser import get_parser

    scan_path = os.path.abspath(args.path)
    if not os.path.isdir(scan_path):
        logger.error("Path '%s' is not a valid directory.", scan_path)
        return 1

    logger.info("Scanning codebase at: %s", scan_path)

    scanner = FileScanner(
        exclude_patterns=args.exclude,
        max_depth=args.depth,
        languages=args.languages,
    )
    files = scanner.scan(scan_path)

    if not files:
        logger.warning("No source files found in '%s'.", scan_path)
        return 1

    logger.info("Found %d source files.", len(files))

    graph_data = GraphData(metadata={"root_path": scan_path, "total_files": len(files)})
    engine = GraphEngine(graph_data)

    for file_path in files:
        rel_path = os.path.relpath(file_path, scan_path)
        language = scanner.detect_language(file_path)
        parser_cls = get_parser(language)
        if parser_cls is None:
            logger.debug("No parser for language '%s', skipping %s", language, rel_path)
            continue

        try:
            parser = parser_cls(file_path, language)
            result = parser.parse()
            engine.add_parse_result(result)
        except Exception as e:
            logger.error("Error parsing %s: %s", rel_path, e)

    # Save graph data
    output_path = args.output or os.path.join(scan_path, ".codegraph", "graph.json")
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    engine.save(output_path)

    stats = engine.get_stats()
    print(f"\nScan complete!")
    print(f"  Files scanned: {stats['total_files']}")
    print(f"  Nodes created: {stats['total_nodes']}")
    print(f"  Edges created: {stats['total_edges']}")
    print(f"  Languages: {', '.join(stats['languages'])}")
    print(f"  Graph saved to: {output_path}")

    return 0


def cmd_search(args: argparse.Namespace) -> int:
    """Execute the search command: search the knowledge graph.

    Args:
        args: Parsed command-line arguments.

    Returns:
        int: Exit code (0 for success, 1 for error).
    """
    from codegraph_pilot.search.engine import SearchEngine
    from codegraph_pilot.graph.engine import GraphEngine

    if not os.path.exists(args.graph_file):
        logger.error("Graph file not found: %s. Run 'scan' first.", args.graph_file)
        return 1

    engine = GraphEngine.load(args.graph_file)
    search = SearchEngine(engine.graph_data)

    results = search.search(
        args.query,
        node_type=args.node_type,
        limit=args.limit,
    )

    if not results:
        print(f"No results found for '{args.query}'.")
        return 0

    print(f"\nSearch results for '{args.query}' ({len(results)} found):\n")
    print(f"{'Score':<8} {'Type':<12} {'Name':<40} {'File'}")
    print("-" * 100)
    for item in results:
        node = item["node"]
        score = item["score"]
        print(f"{score:<8.2f} {node.node_type:<12} {node.name:<40} {node.file}")

    return 0


def cmd_impact(args: argparse.Namespace) -> int:
    """Execute the impact command: predict change impact for a file.

    Args:
        args: Parsed command-line arguments.

    Returns:
        int: Exit code (0 for success, 1 for error).
    """
    from codegraph_pilot.impact.predictor import ImpactPredictor
    from codegraph_pilot.graph.engine import GraphEngine

    if not os.path.exists(args.graph_file):
        logger.error("Graph file not found: %s. Run 'scan' first.", args.graph_file)
        return 1

    engine = GraphEngine.load(args.graph_file)
    predictor = ImpactPredictor(engine.graph_data)

    report = predictor.predict_impact(args.file, max_depth=args.depth)

    if not report["affected_nodes"]:
        print(f"\nNo impact detected for '{args.file}'.")
        return 0

    print(f"\nImpact Analysis for '{args.file}'")
    print(f"{'=' * 60}")
    print(f"  Direct dependents:   {report['direct_count']}")
    print(f"  Indirect dependents: {report['indirect_count']}")
    print(f"  Impact radius:       {report['impact_radius']}")
    print(f"  Total affected:      {report['total_affected']}")
    print()

    if report["affected_nodes"]:
        print(f"{'Severity':<10} {'Type':<12} {'Name':<40} {'File'}")
        print("-" * 100)
        for item in report["affected_nodes"]:
            node = item["node"]
            severity = item["severity"]
            print(f"{severity:<10} {node.node_type:<12} {node.name:<40} {node.file}")

    return 0


def cmd_dashboard(args: argparse.Namespace) -> int:
    """Execute the dashboard command: launch TUI interactive dashboard.

    Args:
        args: Parsed command-line arguments.

    Returns:
        int: Exit code (0 for success, 1 for error).
    """
    from codegraph_pilot.tui.dashboard import Dashboard

    if not os.path.exists(args.graph_file):
        logger.error("Graph file not found: %s. Run 'scan' first.", args.graph_file)
        return 1

    try:
        dashboard = Dashboard(args.graph_file)
        dashboard.run()
    except Exception as e:
        logger.error("Dashboard error: %s", e)
        return 1

    return 0


def cmd_export(args: argparse.Namespace) -> int:
    """Execute the export command: export knowledge graph to various formats.

    Args:
        args: Parsed command-line arguments.

    Returns:
        int: Exit code (0 for success, 1 for error).
    """
    from codegraph_pilot.graph.engine import GraphEngine

    if not os.path.exists(args.graph_file):
        logger.error("Graph file not found: %s. Run 'scan' first.", args.graph_file)
        return 1

    engine = GraphEngine.load(args.graph_file)

    if args.format == "json":
        from codegraph_pilot.export.json_exporter import JsonExporter
        exporter = JsonExporter(engine.graph_data)
        ext = "json"
    elif args.format == "markdown":
        from codegraph_pilot.export.markdown_exporter import MarkdownExporter
        exporter = MarkdownExporter(engine.graph_data)
        ext = "md"
    elif args.format == "html":
        from codegraph_pilot.export.html_exporter import HtmlExporter
        exporter = HtmlExporter(engine.graph_data)
        ext = "html"
    else:
        logger.error("Unknown export format: %s", args.format)
        return 1

    output_path = args.output or f"codegraph_export.{ext}"
    content = exporter.export()

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"Exported to {output_path}")
    return 0


def cmd_stats(args: argparse.Namespace) -> int:
    """Execute the stats command: show statistics about the codebase.

    Args:
        args: Parsed command-line arguments.

    Returns:
        int: Exit code (0 for success, 1 for error).
    """
    from codegraph_pilot.graph.engine import GraphEngine
    from codegraph_pilot.utils.stats import StatsCalculator

    graph_file = args.graph_file
    if not os.path.exists(graph_file):
        # Try scanning first
        scan_path = os.path.abspath(args.path)
        if not os.path.isdir(scan_path):
            logger.error("Path '%s' is not a valid directory.", scan_path)
            return 1
        logger.info("No graph file found. Scanning first...")
        from codegraph_pilot.utils.file_scanner import FileScanner
        from codegraph_pilot.graph.models import GraphData
        from codegraph_pilot.parser import get_parser

        scanner = FileScanner()
        files = scanner.scan(scan_path)
        graph_data = GraphData(metadata={"root_path": scan_path, "total_files": len(files)})
        engine = GraphEngine(graph_data)

        for file_path in files:
            language = scanner.detect_language(file_path)
            parser_cls = get_parser(language)
            if parser_cls is None:
                continue
            try:
                parser = parser_cls(file_path, language)
                result = parser.parse()
                engine.add_parse_result(result)
            except Exception as e:
                logger.error("Error parsing %s: %s", file_path, e)
    else:
        engine = GraphEngine.load(graph_file)

    calc = StatsCalculator(engine.graph_data)
    stats = calc.calculate()

    print("\n" + "=" * 60)
    print("  CodeGraph-Pilot - Codebase Statistics")
    print("=" * 60)
    print(f"  Total files:       {stats['total_files']}")
    print(f"  Total nodes:       {stats['total_nodes']}")
    print(f"  Total edges:       {stats['total_edges']}")
    print(f"  Total lines:       {stats.get('total_lines', 'N/A')}")
    print()

    if stats.get("language_breakdown"):
        print("  Language Breakdown:")
        print(f"  {'Language':<20} {'Files':<10} {'Nodes':<10} {'Lines':<10}")
        print("  " + "-" * 50)
        for lang, data in stats["language_breakdown"].items():
            print(f"  {lang:<20} {data['files']:<10} {data['nodes']:<10} {data.get('lines', 'N/A'):<10}")

    print()

    if stats.get("node_type_breakdown"):
        print("  Node Type Breakdown:")
        print(f"  {'Type':<20} {'Count':<10}")
        print("  " + "-" * 30)
        for ntype, count in stats["node_type_breakdown"].items():
            print(f"  {ntype:<20} {count:<10}")

    print()

    if stats.get("edge_type_breakdown"):
        print("  Edge Type Breakdown:")
        print(f"  {'Type':<20} {'Count':<10}")
        print("  " + "-" * 30)
        for etype, count in stats["edge_type_breakdown"].items():
            print(f"  {etype:<20} {count:<10}")

    if stats.get("complexity"):
        print()
        print("  Complexity Metrics:")
        for key, val in stats["complexity"].items():
            print(f"    {key}: {val:.2f}")

    print("=" * 60)
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    """Main entry point for the CodeGraph-Pilot CLI.

    Args:
        argv: Command-line arguments (defaults to sys.argv[1:]).

    Returns:
        int: Exit code (0 for success, non-zero for error).
    """
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    parser = build_parser()
    args = parser.parse_args(argv)

    if not args.command:
        parser.print_help()
        return 0

    dispatch = {
        "scan": cmd_scan,
        "search": cmd_search,
        "impact": cmd_impact,
        "dashboard": cmd_dashboard,
        "export": cmd_export,
        "stats": cmd_stats,
    }

    handler = dispatch.get(args.command)
    if handler is None:
        parser.print_help()
        return 1

    return handler(args)
