from pathlib import Path
import json
import re
import pyperclip

from rich.text import Text

from textual.app import App, ComposeResult
from textual.events import Key
from textual.binding import Binding  
from textual.widgets import (
    DataTable,
    Input,
    Button,
    RichLog,
    Footer,
    TabbedContent,
    TabPane,
    Switch,
    Label,
)
from textual.containers import Horizontal, Vertical  

try:
    from SiteScanner import SiteScanner
    from ArchiveManager import ArchiveManager
    from ExportManager import ExportManager
except ImportError:
    from lib.SiteScanner import SiteScanner
    from lib.ArchiveManager import ArchiveManager
    from lib.ExportManager import ExportManager


class SiteScannerApp(App):
    """The TUI application interface wrapper built using Textual."""

    CSS_PATH = str(
        Path(__file__).resolve().parent.parent / "assets" / "styles.tcss"
    )

    BINDINGS = [
        Binding("ctrl+a", "analyze_site", "Analyze"),
        Binding("ctrl+c", "copy_current", "Copy", key_display="Ctrl+C"),
        Binding("ctrl+f", "focus_search", "Search"),
        Binding("ctrl+q", "quit", "Quit"),
        Binding("ctrl+x", "clear_current", "Clear"),
    ]

    def __init__(self):
        super().__init__()
        self.scanner_data = None
        self.journal_data = None
        self.history_cache = []

    def compose(self) -> ComposeResult:
        """Assembles screen tabs, interactive input fields, and panels layout."""
        with TabbedContent(initial="tab_scanner", id="main_tabs"):

            with TabPane("Scanner", id="tab_scanner"):
                with Horizontal():
                    yield Input(placeholder="Enter URL", id="url_input")
                    yield Button("Analyze", id="analyze_btn")
                    yield Button("Clear", id="clear_result_btn")  
                    yield Button("Copy", id="copy_result_btn")

                yield RichLog(id="result_log", wrap=True)

            with TabPane("Journal", id="tab_journal"):
                with Horizontal(id="journal_search_bar"):  
                    yield Input(placeholder="Search journal...", id="journal_search")
                    
                    with Vertical(id="switch_container"):
                        yield Label("Highlight:", id="switch_label")
                        yield Switch(value=True, id="highlight_toggle")

                with Vertical(id="table_wrapper"):
                    yield DataTable(id="history_table")

                with Horizontal(id="journal_actions_bar"):
                    yield Button("Select", id="select_btn")
                    yield Button("Delete", id="delete_btn")
                    yield Button("Clear", id="clear_journal_btn")  
                    yield Button("Copy", id="copy_journal_btn")
                    yield Button("Export JSON", id="export_json_btn")
                    yield Button("Export TXT", id="export_txt_btn")

                with Vertical(id="log_wrapper"):
                    yield RichLog(id="journal_log", wrap=True)

        yield Footer()

    def on_key(self, event: Key) -> None:
        """Global listener capturing application-wide key bindings."""
        if event.key == "ctrl+a":
            event.prevent_default()
            self.analyze_site()
            
        elif event.key == "ctrl+c":
            if not isinstance(self.focused, Input):
                event.prevent_default()
                self.copy_current()
                
        elif event.key == "ctrl+x":
            event.prevent_default()
            self.clear_current_log()
                
        elif event.key == "ctrl+f":
            event.prevent_default()
            tabs = self.query_one("#main_tabs", TabbedContent)
            tabs.active = "tab_journal"
            self.query_one("#journal_search", Input).focus()

    def on_mount(self):
        """Initial table structure configuration ran immediately at component mount."""
        table = self.query_one("#history_table", DataTable)
        table.add_columns("ID", "URL", "STATUS", "IP", "DATE")
        table.cursor_type = "row"
        self.load_history()

    def load_history(self):
        """Updates internal application record caches and refreshes view panels."""
        table = self.query_one("#history_table", DataTable)
        table.clear()
        try:
            self.history_cache = list(ArchiveManager().get_history())
        except Exception:
            self.history_cache = []

        for row in self.history_cache:
            table.add_row(*map(str, row))

    def on_input_changed(self, event: Input.Changed):
        """Filters historical search rows and stylizes matches dynamically."""
        if event.input.id != "journal_search":
            return

        query = event.value.lower().strip()
        highlight = self.query_one("#highlight_toggle", Switch).value

        table = self.query_one("#history_table", DataTable)
        table.clear()

        for row in self.history_cache:
            if not query:
                table.add_row(*map(str, row))
                continue

            if not any(query in str(cell).lower() for cell in row):
                continue

            new_row = []
            for cell in row:
                cell_str = str(cell)
                if highlight and query in cell_str.lower():
                    highlighted = Text(cell_str)
                    highlighted.stylize("#ffffff on #ff3333")
                    new_row.append(highlighted)
                else:
                    new_row.append(cell_str)

            table.add_row(*new_row)

    def on_switch_changed(self, event: Switch.Changed):
        """Instantly updates highlight rules whenever switch state flips."""
        if event.switch.id == "highlight_toggle":
            search_input = self.query_one("#journal_search", Input)
            self.on_input_changed(Input.Changed(search_input, search_input.value))

    def format_json_output(self, data_dict) -> Text:
        """Transforms Python dicts into colorized console objects using syntax rules."""
        raw_json = json.dumps(data_dict, indent=4, ensure_ascii=False)
        text = Text(raw_json)

        for match in re.finditer(r'(".*?")\s*:', raw_json):
            text.stylize("bold #ff3333", match.start(1), match.end(1))

        for match in re.finditer(r':\s*([^\n,]+)', raw_json):
            text.stylize("#ffffff", match.start(1), match.end(1))

        return text

    def analyze_site(self):
        """Triggers web analytical pipelines on inputs, logs outputs, saves state."""
        log = self.query_one("#result_log", RichLog)
        url = self.query_one("#url_input", Input).value.strip()

        if not url:
            self.notify("No URL provided", timeout=3)
            return

        if not url.startswith("http"):
            url = "https://" + url

        try:
            res = SiteScanner.analyze(url)
            http = res["http_data"]

            full_data = {
                "url": res["url"],
                "domain": res["domain"],
                "ip": res["ip"],
                "http": {
                    "status": http["status_code"],
                    "response_time": http["response_time_sec"],
                    "page_size_kb": http["page_size_kb"],
                    "redirects": http["redirects"],
                    "security_headers": http["security_headers"],
                    "cookies": http["cookies"],
                },
                "ssl": res["ssl_info"],
                "whois": res["whois"],
                "html": res["html_info"],
                "ports": res["ports"],
                "dns": res["dns"],
            }

            self.scanner_data = full_data

            ArchiveManager().save_result(
                res["url"],
                http["status_code"],
                res["ip"],
                full_data,
            )

            self.load_history()
            log.clear()
            log.write(self.format_json_output(full_data))
            self.notify("Scan completed", timeout=3)

        except Exception as e:
            self.notify(f"ERROR: {e}", timeout=4)

    def open_selected_record(self):
        """Loads data for selected database entries to secondary preview terminal grids."""
        table = self.query_one("#history_table", DataTable)
        journal = self.query_one("#journal_log", RichLog)

        if not table.row_count or table.cursor_row is None:
            self.notify("No record selected", timeout=3)
            return

        row = table.get_row_at(table.cursor_row)
        record_id = int(str(row[0]))

        data = ArchiveManager().get_full_record(record_id)
        self.journal_data = data

        journal.clear()
        journal.write(self.format_json_output(data))
        self.notify("Record loaded", timeout=3)

    def delete_selected_record(self):
        """Removes the currently highlighted grid row data from the database system."""
        table = self.query_one("#history_table", DataTable)

        if not table.row_count or table.cursor_row is None:
            self.notify("No record to delete", timeout=3)
            return

        row = table.get_row_at(table.cursor_row)
        record_id = int(str(row[0]))

        ArchiveManager().delete_record(record_id)
        self.load_history()
        self.notify(f"Deleted ID {record_id}", timeout=3)

    def export_json(self):
        """Saves current active workspace properties structures directly into JSON records."""
        data = self.journal_data or self.scanner_data
        if not data:
            self.notify("Nothing to export", timeout=3)
            return
        path = ExportManager.export_json(data, data.get("url", "unknown"))
        self.notify(f"Exported JSON → {path}", timeout=3)

    def export_txt(self):
        """Saves current active workspace properties structures directly into text files."""
        data = self.journal_data or self.scanner_data
        if not data:
            self.notify("Nothing to export", timeout=3)
            return
        path = ExportManager.export_txt(data, data.get("url", "unknown"))
        self.notify(f"Exported TXT → {path}", timeout=3)

    def copy_result(self):
        """Pushes structured scanner data out directly to the host OS clipboard engine."""
        if self.scanner_data:
            pyperclip.copy(json.dumps(self.scanner_data, indent=2, ensure_ascii=False))
            self.notify("Scanner copied", timeout=3)
        else:
            self.notify("Nothing to copy", timeout=3)

    def copy_journal(self):
        """Extracts text structures out to host system clipboard stores cleanly."""
        table = self.query_one("#history_table", DataTable)
        
        if table.row_count and table.cursor_row is not None:
            row = table.get_row_at(table.cursor_row)
            record_id = int(str(row[0]))
            data = ArchiveManager().get_full_record(record_id)
            
            pyperclip.copy(json.dumps(data, indent=2, ensure_ascii=False))
            self.journal_data = data  
            self.notify("Journal record copied!", timeout=3)
        elif self.journal_data:
            pyperclip.copy(json.dumps(self.journal_data, indent=2, ensure_ascii=False))
            self.notify("Journal record copied!", timeout=3)
        else:
            self.notify("No record selected to copy", timeout=3)

    def copy_current(self):
        """Routes smart contextual copy commands depending on which tab panel sits open."""
        tabs = self.query_one("#main_tabs", TabbedContent)
        if tabs.active == "tab_scanner":
            self.copy_result()
        else:
            self.copy_journal()

    def clear_current_log(self):
        """Wipes terminal logs completely depending on which window tab panel is visible."""
        tabs = self.query_one("#main_tabs", TabbedContent)
        if tabs.active == "tab_scanner":
            self.query_one("#result_log", RichLog).clear()
            self.notify("Scanner output cleared", timeout=2)
        else:
            self.query_one("#journal_log", RichLog).clear()
            self.notify("Journal output cleared", timeout=2)

    def on_button_pressed(self, event: Button.Pressed):
        """Dispatches corresponding component actions upon terminal button trigger events."""
        match event.button.id:
            case "analyze_btn":
                self.analyze_site()
            case "select_btn":
                self.open_selected_record()
            case "delete_btn":
                self.delete_selected_record()
            case "clear_result_btn" | "clear_journal_btn":  
                self.clear_current_log()
            case "export_json_btn":
                self.export_json()
            case "export_txt_btn":
                self.export_txt()
            case "copy_result_btn":
                self.copy_result()
            case "copy_journal_btn":
                self.copy_journal()


if __name__ == "__main__":
    SiteScannerApp().run()