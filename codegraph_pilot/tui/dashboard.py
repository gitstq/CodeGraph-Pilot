"""TUI dashboard with interactive navigation for CodeGraph-Pilot."""

import curses
import os
from collections import defaultdict
from typing import Any, Dict, List, Optional

from codegraph_pilot.graph.engine import GraphEngine
from codegraph_pilot.tui.widgets import DetailWidget, ListWidget


class Dashboard:
    """Interactive TUI dashboard for exploring the code knowledge graph.

    Provides a split-pane interface with a node list on the left and
    detail view on the right. Supports keyboard navigation, search,
    and dependency browsing.

    Key bindings:
        Up/Down: Navigate node list
        Enter: Expand/select node
        /: Search nodes
        q/Esc: Quit
        Tab: Switch focus between panels
    """

    def __init__(self, graph_file: str) -> None:
        """Initialize the dashboard.

        Args:
            graph_file: Path to the graph JSON data file.
        """
        self.graph_file = graph_file
        self.engine = GraphEngine.load(graph_file)
        self.running = True
        self.search_mode = False
        self.search_buffer = ""
        self.focus = "list"  # "list" or "detail"
        self.status_message = "Press / to search, q to quit, Tab to switch panels"
        self.expanded_nodes: Dict[str, bool] = {}

    def run(self) -> None:
        """Launch the TUI dashboard."""
        try:
            curses.wrapper(self._run)
        except KeyboardInterrupt:
            pass

    def _run(self, stdscr: curses.window) -> None:
        """Main TUI loop.

        Args:
            stdscr: The standard curses screen.
        """
        # Initialize curses
        curses.curs_set(0)
        curses.noecho()
        curses.cbreak()
        stdscr.keypad(True)

        # Initialize colors
        if curses.has_colors():
            curses.start_color()
            curses.use_default_colors()
            ListWidget.init_colors()

        # Create layout
        max_y, max_x = stdscr.getmaxyx()
        left_width = max(50, max_x // 2)
        right_width = max_x - left_width

        left_win = stdscr.derwin(max_y, left_width, 0, 0)
        right_win = stdscr.derwin(max_y, right_width, 0, left_width)

        # Create widgets
        list_widget = ListWidget(left_win)
        detail_widget = DetailWidget(right_win)

        # Load data
        items = self._build_node_list()
        list_widget.set_items(items)

        # Initial draw
        self._draw_header(stdscr)
        list_widget.draw()
        self._update_detail(list_widget, detail_widget)
        detail_widget.draw()
        self._draw_status(stdscr)
        curses.doupdate()

        # Main loop
        while self.running:
            try:
                key = stdscr.getch()
            except curses.error:
                continue

            self._handle_key(key, stdscr, list_widget, detail_widget)

            # Redraw
            self._draw_header(stdscr)
            list_widget.draw()
            detail_widget.draw()
            self._draw_status(stdscr)
            curses.doupdate()

    def _handle_key(
        self,
        key: int,
        stdscr: curses.window,
        list_widget: ListWidget,
        detail_widget: DetailWidget,
    ) -> None:
        """Handle keyboard input.

        Args:
            key: The key code pressed.
            stdscr: The standard curses screen.
            list_widget: The list widget.
            detail_widget: The detail widget.
        """
        if self.search_mode:
            self._handle_search_key(key, stdscr, list_widget, detail_widget)
            return

        if key == curses.KEY_UP or key == ord("k"):
            list_widget.move_up()
            self._update_detail(list_widget, detail_widget)
        elif key == curses.KEY_DOWN or key == ord("j"):
            list_widget.move_down()
            self._update_detail(list_widget, detail_widget)
        elif key == curses.KEY_PPAGE:
            for _ in range(10):
                list_widget.move_up()
            self._update_detail(list_widget, detail_widget)
        elif key == curses.KEY_NPAGE:
            for _ in range(10):
                list_widget.move_down()
            self._update_detail(list_widget, detail_widget)
        elif key == ord("\t"):
            self.focus = "detail" if self.focus == "list" else "list"
            self.status_message = f"Focus: {self.focus}"
        elif key == ord("/") or key == curses.KEY_F5:
            self.search_mode = True
            self.search_buffer = ""
            self.status_message = "Search: "
            curses.curs_set(1)
        elif key == ord("q") or key == 27:  # q or Esc
            self.running = False
        elif key == ord("e") or key == curses.KEY_ENTER or key == 10:
            self._expand_node(list_widget, detail_widget)

    def _handle_search_key(
        self,
        key: int,
        stdscr: curses.window,
        list_widget: ListWidget,
        detail_widget: DetailWidget,
    ) -> None:
        """Handle key input in search mode.

        Args:
            key: The key code pressed.
            stdscr: The standard curses screen.
            list_widget: The list widget.
            detail_widget: The detail widget.
        """
        if key == 27:  # Esc
            self.search_mode = False
            self.search_buffer = ""
            list_widget.filter("")
            self.status_message = "Search cancelled"
            curses.curs_set(0)
        elif key == curses.KEY_BACKSPACE or key == 127 or key == 8:
            if self.search_buffer:
                self.search_buffer = self.search_buffer[:-1]
                list_widget.filter(self.search_buffer)
                self.status_message = f"Search: {self.search_buffer}"
        elif key == curses.KEY_ENTER or key == 10:
            self.search_mode = False
            curses.curs_set(0)
            item = list_widget.get_selected_item()
            if item:
                self.status_message = f"Selected: {item.get('name', 'unknown')}"
            else:
                self.status_message = "No match found"
        elif 32 <= key <= 126:  # Printable characters
            self.search_buffer += chr(key)
            list_widget.filter(self.search_buffer)
            self.status_message = f"Search: {self.search_buffer}"

    def _expand_node(
        self,
        list_widget: ListWidget,
        detail_widget: DetailWidget,
    ) -> None:
        """Expand or collapse a node to show its children.

        Args:
            list_widget: The list widget.
            detail_widget: The detail widget.
        """
        item = list_widget.get_selected_item()
        if not item:
            return

        node_id = item.get("id", "")
        if not node_id:
            return

        if self.expanded_nodes.get(node_id, False):
            self.expanded_nodes[node_id] = False
            self.status_message = f"Collapsed: {item.get('name', 'unknown')}"
        else:
            self.expanded_nodes[node_id] = True
            neighbors = self.engine.find_neighbors(node_id)
            self.status_message = f"Expanded: {item.get('name', 'unknown')} ({len(neighbors)} neighbors)"

        # Rebuild list with expanded items
        items = self._build_node_list()
        list_widget.set_items(items)
        self._update_detail(list_widget, detail_widget)

    def _update_detail(
        self,
        list_widget: ListWidget,
        detail_widget: DetailWidget,
    ) -> None:
        """Update the detail widget with the selected node's information.

        Args:
            list_widget: The list widget.
            detail_widget: The detail widget.
        """
        item = list_widget.get_selected_item()
        if not item:
            detail_widget.set_node(None)
            return

        node_id = item.get("id", "")
        node = self.engine.find_node(node_id)

        if not node:
            detail_widget.set_node(item)
            return

        # Get dependencies and dependents
        deps = self.engine.find_neighbors(node_id)
        dep_list = [
            {"name": n.name, "type": n.node_type}
            for n in deps
        ]

        dependents = self.engine.find_incoming(node_id)
        dependent_list = [
            {"name": n.name, "type": n.node_type}
            for n in dependents
        ]

        detail_widget.set_node(
            {
                "name": node.name,
                "type": node.node_type,
                "file": node.file,
                "line_start": node.line_start,
                "line_end": node.line_end,
                "language": node.language,
                "metadata": node.metadata,
            },
            dependencies=dep_list,
            dependents=dependent_list,
        )

    def _build_node_list(self) -> List[Dict[str, Any]]:
        """Build the node list for the list widget.

        Returns:
            A list of item dictionaries for display.
        """
        items: List[Dict[str, Any]] = []
        for node in self.engine.graph_data.nodes.values():
            items.append({
                "id": node.id,
                "name": node.name,
                "type": node.node_type,
                "file": node.file,
                "line_start": node.line_start,
                "line_end": node.line_end,
                "language": node.language,
            })

        # Sort by type then name
        type_order = {"module": 0, "class": 1, "function": 2, "variable": 3}
        items.sort(key=lambda x: (type_order.get(x["type"], 99), x["name"].lower()))

        return items

    def _draw_header(self, stdscr: curses.window) -> None:
        """Draw the header bar.

        Args:
            stdscr: The standard curses screen.
        """
        max_y, max_x = stdscr.getmaxyx()
        stats = self.engine.get_stats()

        header = (
            f" CodeGraph-Pilot | "
            f"Files: {stats['total_files']} | "
            f"Nodes: {stats['total_nodes']} | "
            f"Edges: {stats['total_edges']} | "
            f"Languages: {', '.join(stats['languages'][:5])}"
        )
        header = header[:max_x - 1]

        try:
            stdscr.addstr(0, 0, header, curses.A_REVERSE | curses.A_BOLD)
            stdscr.chgat(0, 0, len(header), curses.A_REVERSE)
        except curses.error:
            pass

    def _draw_status(self, stdscr: curses.window) -> None:
        """Draw the status bar at the bottom of the screen.

        Args:
            stdscr: The standard curses screen.
        """
        max_y, max_x = stdscr.getmaxyx()
        if max_y < 2:
            return

        status = self.status_message[:max_x - 1]
        y = max_y - 1

        try:
            stdscr.addstr(y, 0, status, curses.A_REVERSE)
            stdscr.chgat(y, 0, len(status), curses.A_REVERSE)
        except curses.error:
            pass
