"""TUI widget components for CodeGraph-Pilot."""

import curses
from typing import Any, Dict, List, Optional, Tuple


class Widget:
    """Base widget class for the TUI dashboard.

    Provides basic rendering and input handling for TUI components.
    """

    def __init__(self, win: curses.window) -> None:
        """Initialize the widget.

        Args:
            win: The curses window to render in.
        """
        self.win = win
        self.height, self.width = win.getmaxyx()
        self.selected: int = 0
        self.scroll_offset: int = 0

    def resize(self, height: int, width: int) -> None:
        """Resize the widget.

        Args:
            height: New height.
            width: New width.
        """
        self.height = height
        self.width = width

    def draw_border(self, title: str = "") -> None:
        """Draw a border around the widget with an optional title.

        Args:
            title: Optional title text to display in the top-left corner.
        """
        try:
            self.win.border()
            if title:
                display_title = title[:self.width - 4]
                self.win.addstr(0, 2, f" {display_title} ", curses.A_BOLD)
        except curses.error:
            pass

    def draw_text(self, y: int, x: int, text: str, attr: int = 0) -> None:
        """Draw text at a specific position, clipping to widget bounds.

        Args:
            y: Row position.
            x: Column position.
            text: Text to draw.
            attr: Curses text attributes.
        """
        if y < 0 or y >= self.height:
            return
        if x < 0:
            text = text[-x:]
            x = 0
        available = self.width - x - 1
        if available <= 0:
            return
        text = text[:available]
        try:
            self.win.addstr(y, x, text, attr)
        except curses.error:
            pass

    def draw_centered(self, y: int, text: str, attr: int = 0) -> None:
        """Draw centered text on a row.

        Args:
            y: Row position.
            text: Text to draw.
            attr: Curses text attributes.
        """
        x = max(0, (self.width - len(text)) // 2)
        self.draw_text(y, x, text, attr)

    def clear(self) -> None:
        """Clear the widget area."""
        self.win.clear()
        self.win.erase()

    def refresh(self) -> None:
        """Refresh the widget display."""
        self.win.noutrefresh()


class ListWidget(Widget):
    """A scrollable list widget for displaying items.

    Supports keyboard navigation with arrow keys, selection highlighting,
    and color-coded items.
    """

    # Color pairs (initialized in init_colors)
    COLOR_HIGHLIGHT = 1
    COLOR_FUNCTION = 2
    COLOR_CLASS = 3
    COLOR_MODULE = 4
    COLOR_VARIABLE = 5
    COLOR_HEADER = 6
    COLOR_BORDER = 7
    COLOR_SEARCH = 8

    def __init__(self, win: curses.window) -> None:
        """Initialize the list widget.

        Args:
            win: The curses window to render in.
        """
        super().__init__(win)
        self.items: List[Dict[str, Any]] = []
        self.filtered_items: List[Dict[str, Any]] = []
        self.filter_text: str = ""

    @classmethod
    def init_colors(cls) -> None:
        """Initialize color pairs for the TUI.

        Must be called after curses.initscr() and curses.start_color().
        """
        if not curses.has_colors():
            return
        curses.init_pair(cls.COLOR_HIGHLIGHT, curses.COLOR_BLACK, curses.COLOR_CYAN)
        curses.init_pair(cls.COLOR_FUNCTION, curses.COLOR_GREEN, curses.COLOR_BLACK)
        curses.init_pair(cls.COLOR_CLASS, curses.COLOR_BLUE, curses.COLOR_BLACK)
        curses.init_pair(cls.COLOR_MODULE, curses.COLOR_YELLOW, curses.COLOR_BLACK)
        curses.init_pair(cls.COLOR_VARIABLE, curses.COLOR_MAGENTA, curses.COLOR_BLACK)
        curses.init_pair(cls.COLOR_HEADER, curses.COLOR_WHITE, curses.COLOR_BLACK)
        curses.init_pair(cls.COLOR_BORDER, curses.COLOR_CYAN, curses.COLOR_BLACK)
        curses.init_pair(cls.COLOR_SEARCH, curses.COLOR_WHITE, curses.COLOR_BLUE)

    def set_items(self, items: List[Dict[str, Any]]) -> None:
        """Set the items to display.

        Args:
            items: A list of item dictionaries with 'name', 'type', 'file' keys.
        """
        self.items = items
        self.filtered_items = items
        self.selected = 0
        self.scroll_offset = 0

    def filter(self, query: str) -> None:
        """Filter items by a query string.

        Args:
            query: The filter query (case-insensitive substring match).
        """
        self.filter_text = query
        if not query:
            self.filtered_items = self.items
        else:
            query_lower = query.lower()
            self.filtered_items = [
                item for item in self.items
                if query_lower in item.get("name", "").lower()
                or query_lower in item.get("file", "").lower()
                or query_lower in item.get("type", "").lower()
            ]
        self.selected = 0
        self.scroll_offset = 0

    def get_selected_item(self) -> Optional[Dict[str, Any]]:
        """Get the currently selected item.

        Returns:
            The selected item dictionary, or None if no items.
        """
        if 0 <= self.selected < len(self.filtered_items):
            return self.filtered_items[self.selected]
        return None

    def move_up(self) -> None:
        """Move the selection up by one."""
        if self.selected > 0:
            self.selected -= 1
            if self.selected < self.scroll_offset:
                self.scroll_offset = self.selected

    def move_down(self) -> None:
        """Move the selection down by one."""
        if self.selected < len(self.filtered_items) - 1:
            self.selected += 1
            visible_lines = self.height - 3  # Account for border and header
            if self.selected >= self.scroll_offset + visible_lines:
                self.scroll_offset = self.selected - visible_lines + 1

    def draw(self) -> None:
        """Draw the list widget."""
        self.clear()
        self.draw_border("Nodes")

        # Header
        if self.height > 2:
            header = f" {'Type':<10} {'Name':<30} {'File':<40}"
            self.draw_text(1, 1, header[:self.width - 2], curses.A_BOLD | curses.color_pair(self.COLOR_HEADER))
            try:
                self.win.hline(2, 1, curses.ACS_HLINE, self.width - 2)
            except curses.error:
                pass

        # Items
        visible_lines = max(0, self.height - 3)
        for i in range(visible_lines):
            idx = self.scroll_offset + i
            y = i + 2
            if idx >= len(self.filtered_items):
                break

            item = self.filtered_items[idx]
            name = item.get("name", "unknown")
            ntype = item.get("type", "module")
            file_name = item.get("file", "").split("/")[-1] if item.get("file") else ""

            # Color by type
            color = self._get_type_color(ntype)

            if idx == self.selected:
                line = f" {ntype:<10} {name:<30} {file_name:<40}"
                line = line[:self.width - 2]
                try:
                    self.win.addstr(y, 1, line, curses.color_pair(self.COLOR_HIGHLIGHT) | curses.A_BOLD)
                except curses.error:
                    pass
            else:
                self.draw_text(y, 1, f" {ntype:<10}", color)
                self.draw_text(y, 12, f"{name:<30}", color)
                self.draw_text(y, 43, f"{file_name:<40}", curses.A_NORMAL)

        # Status bar
        if self.height > 1:
            status = f" [{self.selected + 1}/{len(self.filtered_items)}]"
            if self.filter_text:
                status += f" Filter: {self.filter_text}"
            self.draw_text(self.height - 1, 1, status[:self.width - 2], curses.A_DIM)

        self.refresh()

    def _get_type_color(self, node_type: str) -> int:
        """Get the color pair for a node type.

        Args:
            node_type: The node type string.

        Returns:
            A curses color pair attribute.
        """
        color_map = {
            "function": self.COLOR_FUNCTION,
            "class": self.COLOR_CLASS,
            "module": self.COLOR_MODULE,
            "variable": self.COLOR_VARIABLE,
        }
        pair = color_map.get(node_type, self.COLOR_HEADER)
        return curses.color_pair(pair)


class DetailWidget(Widget):
    """A widget for displaying detailed information about a selected node.

    Shows node name, type, file, line range, and dependency information.
    """

    def __init__(self, win: curses.window) -> None:
        """Initialize the detail widget.

        Args:
            win: The curses window to render in.
        """
        super().__init__(win)
        self.node_info: Optional[Dict[str, Any]] = None
        self.dependencies: List[Dict[str, str]] = []
        self.dependents: List[Dict[str, str]] = []

    def set_node(
        self,
        node_info: Optional[Dict[str, Any]],
        dependencies: Optional[List[Dict[str, str]]] = None,
        dependents: Optional[List[Dict[str, str]]] = None,
    ) -> None:
        """Set the node to display details for.

        Args:
            node_info: A dictionary with node information.
            dependencies: List of outgoing dependency dictionaries.
            dependents: List of incoming dependent dictionaries.
        """
        self.node_info = node_info
        self.dependencies = dependencies or []
        self.dependents = dependents or []

    def draw(self) -> None:
        """Draw the detail widget."""
        self.clear()
        self.draw_border("Details")

        if not self.node_info:
            self.draw_centered(self.height // 2, "No node selected", curses.A_DIM)
            self.refresh()
            return

        y = 1
        name = self.node_info.get("name", "unknown")
        ntype = self.node_info.get("type", "module")
        file_path = self.node_info.get("file", "N/A")
        line_start = self.node_info.get("line_start", 0)
        line_end = self.node_info.get("line_end", 0)
        language = self.node_info.get("language", "N/A")

        self.draw_text(y, 1, f" Name: ", curses.A_BOLD)
        self.draw_text(y, 7, name[:self.width - 8], curses.A_BOLD | ListWidget.COLOR_HEADER)
        y += 1

        self.draw_text(y, 1, f" Type: ", curses.A_BOLD)
        color = ListWidget._get_type_color(None, ntype) if hasattr(ListWidget, '_get_type_color') else curses.A_NORMAL
        self.draw_text(y, 7, ntype, color)
        y += 1

        self.draw_text(y, 1, f" File: ", curses.A_BOLD)
        self.draw_text(y, 7, file_path[:self.width - 8], curses.A_NORMAL)
        y += 1

        self.draw_text(y, 1, f" Lines: ", curses.A_BOLD)
        self.draw_text(y, 8, f"{line_start}-{line_end}", curses.A_NORMAL)
        y += 1

        self.draw_text(y, 1, f" Language: ", curses.A_BOLD)
        self.draw_text(y, 11, language, curses.A_NORMAL)
        y += 2

        # Dependencies
        if y < self.height - 2:
            self.draw_text(y, 1, f" Dependencies ({len(self.dependencies)}):", curses.A_BOLD)
            y += 1
            for dep in self.dependencies[:max(0, (self.height - y - 4) // 2)]:
                if y >= self.height - 3:
                    break
                dep_name = dep.get("name", "unknown")
                dep_type = dep.get("type", "")
                self.draw_text(y, 3, f"-> {dep_name} ({dep_type})", curses.A_DIM)
                y += 1

        # Dependents
        if y < self.height - 2:
            y += 1
            self.draw_text(y, 1, f" Dependents ({len(self.dependents)}):", curses.A_BOLD)
            y += 1
            for dep in self.dependents[:max(0, (self.height - y - 2) // 2)]:
                if y >= self.height - 1:
                    break
                dep_name = dep.get("name", "unknown")
                dep_type = dep.get("type", "")
                self.draw_text(y, 3, f"<- {dep_name} ({dep_type})", curses.A_DIM)
                y += 1

        self.refresh()
