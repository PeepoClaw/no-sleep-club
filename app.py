"""
No Sleep Club - Main Application
Cyberpunk-themed venue management, bartender POS, and gambling audit system.
"""
import sys
import json  # For Previous Nights session loading
from pathlib import Path

# Add package directory to path for easy imports
pkg_dir = Path(__file__).parent
sys.path.insert(0, str(pkg_dir))

# Import core modules
from data_manager import DataManager
from event_logger import EventLogger
from gamba_engine import GambaEngine
from pos_engine import Drink, POSManager

try:
    from PyQt6.QtWidgets import (
        QApplication,
        QMainWindow,
        QWidget,
        QVBoxLayout,
        QHBoxLayout,
        QStackedWidget,
        QListWidget,
        QListWidgetItem,
        QLabel,
        QLineEdit,
        QPushButton,
        QGroupBox,
        QFrame,
        QScrollArea, 
        QMessageBox,
        QFileDialog,
        QTextEdit
    )
    from PyQt6.QtCore import Qt, QTimer
    from PyQt6.QtGui import QFont, QColor, QIcon
except ImportError:
    print("PyQt6 not installed. Run: pip install PyQt6")
    sys.exit(1)

# Constants
APP_NAME = "No Sleep Club"
DEFAULT_DATA_FILE = pkg_dir / "data" / "venue_data.json"
AUDIT_LOG_FILE = pkg_dir / "data" / "audit_log.json"
HISTORICAL_DIR = pkg_dir / "history"


class CyberpunkTheme:
    """Cyberpunk neon nightclub color scheme."""
    
    # Primary colors
    PRIMARY_PURPLE = QColor(138, 43, 226)
    PRIMARY_BLUE = QColor(0, 120, 212)
    PINK_ACCENT = QColor(255, 107, 181)
    
    # Background
    DARK_BG = QColor(10, 10, 20)
    PANEL_BG = QColor(15, 15, 30)
    
    # Text
    LIGHT_TEXT = QColor(240, 240, 255)
    MEDIUM_TEXT = QColor(180, 180, 200)
    
    @classmethod
    def get_stylesheet(cls):
        """Return base stylesheet for cyberpunk theme."""
        return f"""
        QMainWindow {{
            background-color: {cls.DARK_BG.name()};
        }}
        QGroupBox {{
            border: 2px solid {cls.PRIMARY_PURPLE.name()};
            border-radius: 8px;
            margin-top: 10px;
            font-weight: bold;
        }}
        QGroupBox::title {{
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px;
            color: {cls.PRIMARY_PURPLE.name()};
        }}
        QPushButton {{
            background-color: {cls.PRIMARY_BLUE.name()};
            color: white;
            border-radius: 4px;
            padding: 8px 16px;
            font-weight: bold;
        }}
        QPushButton:hover {{
            background-color: {cls.PINK_ACCENT.name()};
        }}
        QLineEdit, QComboBox {{
            background-color: {cls.PANEL_BG.name()};
            border: 1px solid {cls.PRIMARY_PURPLE.name()};
            color: {cls.LIGHT_TEXT.name()};
            padding: 6px;
            border-radius: 4px;
        }}
        QListWidget {{
            background-color: {cls.PANEL_BG.name()};
            border: 1px solid {cls.MEDIUM_TEXT.name()};
            color: {cls.LIGHT_TEXT.name()};
        }}
        QLabel {{
            color: {cls.MEDIUM_TEXT.name()};
        }}
        """


class DashboardWidget(QWidget):
    """Global dashboard showing cumulative venue analytics."""
    
    def __init__(self, data_manager):
        super().__init__()
        self.data_manager = data_manager
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # Title
        title_label = QLabel("📊 DASHBOARD - GLOBAL VIEW")
        title_label.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        title_label.setStyleSheet(f"color: {CyberpunkTheme.PRIMARY_PURPLE.name()}; font-weight: bold;")
        layout.addWidget(title_label)
        
        # Stats grid
        stats_layout = QHBoxLayout()
        
        self.total_sales_label = self.create_stat_card("Total Drink Sales", "0 gil")
        self.gamba_rolls_label = self.create_stat_card("Gamba Rolls", "0")
        self.house_earnings_label = self.create_stat_card("House Earnings", "0 gil")
        
        stats_layout.addWidget(self.total_sales_label)
        stats_layout.addWidget(self.gamba_rolls_label)
        stats_layout.addWidget(self.house_earnings_label)
        layout.addLayout(stats_layout)
        
        # Refresh button
        refresh_btn = QPushButton("🔄 Refresh Data")
        refresh_btn.clicked.connect(lambda: self.update_stats())
        layout.addWidget(refresh_btn)
    
    def create_stat_card(self, title, value):
        card = QFrame()
        card.setStyleSheet(f"background-color: {CyberpunkTheme.PANEL_BG.name()}; border-radius: 8px; padding: 15px;")
        layout = QVBoxLayout(card)
        
        lbl_title = QLabel(title)
        lbl_value = QLabel(value)
        lbl_value.setFont(QFont("Arial", 24, QFont.Weight.Bold))
        lbl_value.setStyleSheet(f"color: {CyberpunkTheme.PRIMARY_PURPLE.name()};")
        
        layout.addWidget(lbl_title)
        layout.addWidget(lbl_value)
        return card
    
    def update_stats(self):
        """Update dashboard with current data."""
        # Get sales summary
        sales_summary = self.data_manager.get_sales_summary()
        
        # Update total sales display
        if hasattr(self, 'total_sales_label'):
            self.total_sales_label.setText(f"{sales_summary['total_revenue']:,.2f} gil")
        
        # Get gamba history count
        jackpot_state = self.data_manager.get_jackpot_state()
        current_jackpot = jackpot_state.get('current', 0)
        base_jackpot = jackpot_state.get('base', 0)
        house_earnings = jackpot_state.get('house_earnings', 0)
        
        # Update gamba rolls display
        if hasattr(self, 'gamba_rolls_label'):
            roll_count = current_jackpot - base_jackpot
            self.gamba_rolls_label.setText(f"{roll_count:,} gil")
        
        # Update house earnings display  
        if hasattr(self, 'house_earnings_label'):
            self.house_earnings_label.setText(f"{house_earnings:,.2f} gil")


class POSWidget(QWidget):
    """Bartender POS interface for drink sales and shift tracking."""
    
    def __init__(self, pos_manager, data_manager):
        super().__init__()
        self.pos_manager = pos_manager
        self.data_manager = data_manager
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # Shift info section
        shift_group = QGroupBox("🍸 SHIFT INFORMATION")
        shift_layout = QHBoxLayout(shift_group)
        
        bartender_input = QLineEdit()
        bartender_input.setPlaceholderText("Enter bartender name...")
        self.bartender_input = bartender_input  # Fixed: define then assign
        
        starting_gil_label = QLabel("Starting Gil:")
        self.starting_gil_input = QLineEdit("0")
        
        shift_layout.addWidget(bartender_input)
        shift_layout.addWidget(starting_gil_label)
        shift_layout.addWidget(self.starting_gil_input)
        layout.addWidget(shift_group)
        
        # Drink sales section
        sales_group = QGroupBox("💰 DRINK SALES")
        sales_layout = QVBoxLayout(sales_group)
        
        # Quantity buttons
        qty_btn_layout = QHBoxLayout()
        qty_btn_layout.setSpacing(10)
        
        for qty in [1, 5, 10, 25, 50]:
            btn = QPushButton(f"x{qty}")
            btn.setStyleSheet(f"background-color: {CyberpunkTheme.PRIMARY_BLUE.name()}; color: white; border-radius: 4px; padding: 8px;")
            btn.clicked.connect(lambda checked, q=qty: self.add_quick_quantity(q))
            qty_btn_layout.addWidget(btn)
        
        sales_layout.addLayout(qty_btn_layout)
        
        # Sales log display
        self.sales_log_label = QLabel("No sales recorded yet...")
        self.sales_log_label.setStyleSheet(f"color: {CyberpunkTheme.MEDIUM_TEXT.name()}; padding: 10px;")
        sales_layout.addWidget(self.sales_log_label)
        layout.addWidget(sales_group)
    
    def add_quick_quantity(self, qty):
        """Add quick quantity button click handler."""
        bartender_name = self.bartender_input.text().strip()
        starting_gil = int(self.starting_gil_input.text())
        
        # Default drink and price
        default_drink = "House Special"
        default_price = 50000
        
        # Create sale entry
        sale_entry = f"{default_drink} x{qty} @ {default_price:,} gil | Total: {default_price * qty:,} gil"
        
        # Add to sales log with timestamp
        import datetime
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.sales_log_label.setText(f"{timestamp}: {sale_entry}")
        
        # Log event for audit trail (removed - not implemented)
        # Log event for audit trail (removed - not implemented)
    
    def add_sale(self, drink_name, quantity, price):
        """Add a sale to the log."""
        entry = f"{drink_name} x{quantity} @ {price:,} gil"
        self.sales_log.addItem(entry)


class GambaWidget(QWidget):
    """Gamba gambling system with jackpot mechanics."""
    
    def __init__(self, gamba_engine, data_manager):
        super().__init__()
        self.gamba_engine = gamba_engine
        self.data_manager = data_manager
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # Jackpot display
        jackpot_label = QLabel(f"🎰 JACKPOT: {self.gamba_engine.get_current_jackpot():,} gil")
        jackpot_label.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        jackpot_label.setStyleSheet(f"color: {CyberpunkTheme.PRIMARY_PURPLE.name()}; background-color: {CyberpunkTheme.PANEL_BG.name()}; padding: 15px; border-radius: 8px;")
        layout.addWidget(jackpot_label)
        
        # Player input
        player_group = QGroupBox("🎲 PLAYER INPUT")
        player_layout = QVBoxLayout(player_group)
        
        self.player_name_input = QLineEdit()
        self.player_name_input.setPlaceholderText("Enter player name...")
        
        rolls_input = QLineEdit()
        rolls_input.setPlaceholderText("Number of rolls to purchase (e.g., 100)...")
        self.rolls_input = rolls_input  # Fixed: define then assign
        
        paste_box = QScrollArea()
        paste_widget = QWidget()
        paste_layout = QVBoxLayout(paste_widget)
        self.rolls_textbox = QTextEdit()
        self.rolls_textbox.setPlaceholderText("Paste roll results here...")
        paste_layout.addWidget(self.rolls_textbox)
        paste_box.setWidget(paste_widget)
        
        player_layout.addWidget(self.player_name_input)
        player_layout.addWidget(rolls_input)
        player_layout.addWidget(paste_box)
        layout.addWidget(player_group)
        
        # Action buttons
        btn_layout = QHBoxLayout()
        
        roll_btn = QPushButton("🎲 Process Rolls")
        roll_btn.clicked.connect(self.process_rolls)
        btn_layout.addWidget(roll_btn)
        
        yell_btn = QPushButton("📢 Generate /yell")
        yell_btn.clicked.connect(self.generate_yell_command)
        btn_layout.addWidget(yell_btn)
        
        layout.addLayout(btn_layout)
    
    def process_rolls(self):
        """Process a batch of rolls."""
        player_name = self.player_name_input.text().strip()
        roll_count_str = self.rolls_input.text().strip()
        
        if not roll_count_str:
            QMessageBox.warning(self, "No Rolls", "Please enter number of rolls to process.")
            return
        
        try:
            roll_count = int(roll_count_str)
        except ValueError:
            QMessageBox.warning(self, "Invalid Input", "Please enter a valid number for rolls.")
            return
        
        # Get current jackpot state
        jackpot_state = self.gamba_engine.get_jackpot_state()
        base_jackpot = jackpot_state.get('base', 1000000)
        roll_cost = int(jackpot_state.get('roll_cost', 50000))
        
        # Calculate total cost
        total_cost = roll_count * roll_cost
        
        # Generate random roll results (simulated)
        import random
        wins = 0
        roll_results = []
        for i in range(roll_count):
            result = random.randint(1, 69)
            roll_results.append(result)
            if result == 69:
                wins += 1
                # Add to jackpot
                self.gamba_engine.add_to_jackpot(base_jackpot // 100)
        
        # Update display
        results_text = f"Processed {roll_count} rolls for {total_cost:,} gil\nWins (69): {wins}\nJackpot increased by: {wins * base_jackpot // 100:,} gil"
        self.rolls_textbox.setText(results_text)
        
        # Log event
        self.data_manager.log_event({
            'type': 'gamba_roll',
            'player': player_name,
            'rolls': roll_count,
            'cost': total_cost,
            'wins': wins,
            'timestamp': datetime.datetime.now().isoformat()
        })
    
    def generate_yell_command(self):
        """Generate /yell command for winning rolls."""
        player_name = self.player_name_input.text().strip() or "Player"
        roll_count_str = self.rolls_input.text().strip() or "100"
        
        try:
            roll_count = int(roll_count_str)
        except ValueError:
            roll_count = 100
        
        # Generate yell command
        yell_text = f"/yell {player_name} just rolled {roll_count} times and hit the jackpot!"
        self.rolls_textbox.setText(yell_text)
    



class AuditWidget(QWidget):
    """Audit logging and reporting system."""
    
    def __init__(self, event_logger, data_manager):
        super().__init__()
        self.event_logger = event_logger
        self.data_manager = data_manager
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        title_label = QLabel("📋 AUDIT LOG")
        title_label.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title_label.setStyleSheet(f"color: {CyberpunkTheme.PRIMARY_BLUE.name()};")
        layout.addWidget(title_label)
        
        # Audit log display
        self.audit_log_label = QLabel("Loading audit logs...")
        self.audit_log_label.setStyleSheet(f"color: {CyberpunkTheme.MEDIUM_TEXT.name()}; padding: 10px;")
        layout.addWidget(self.audit_log_label)
        
        # Action buttons
        btn_layout = QHBoxLayout()
        
        generate_report_btn = QPushButton("📄 Generate Report")
        generate_report_btn.clicked.connect(self.generate_report)
        btn_layout.addWidget(generate_report_btn)
        
        save_screenshot_btn = QPushButton("📸 Save Screenshot")
        save_screenshot_btn.clicked.connect(self.save_screenshot)
        btn_layout.addWidget(save_screenshot_btn)
        
        layout.addLayout(btn_layout)
    
    def generate_report(self):
        """Generate and display audit report."""
        # Get all audit logs
        audit_logs = self.event_logger.get_audit_logs()
        
        if not audit_logs:
            QMessageBox.information(self, "No Logs", "No audit logs found.")
            return
        
        # Format report
        import datetime
        total_events = len(audit_logs)
        event_types = {}
        for log in audit_logs:
            event_type = log.get('type', 'unknown')
            event_types[event_type] = event_types.get(event_type, 0) + 1
        
        report_text = f"AUDIT REPORT\nGenerated: {datetime.datetime.now().isoformat()}\n{'='*40}\n"
        report_text += f"Total Events: {total_events}\n\n"
        report_text += "Events by Type:\n"
        for event_type, count in sorted(event_types.items(), key=lambda x: x[1], reverse=True):
            report_text += f"  - {event_type}: {count}\n"
        
        # Display report
        self.audit_log_label.setText(report_text)
    
    def save_screenshot(self):
        """Save current view as image."""
        from PyQt6.QtWidgets import QScreen
        screen = QScreen.primary()
        if screen:
            geometry = self.geometry()
            screenshot_path = f"{self.data_manager.get_data_dir()}/audit_screenshot_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            
            # Create offscreen buffer
            from PyQt6.QtWidgets import QOffscreenScreen
            with QOffscreenScreen():
                screenshot = screen.grabWindow(self.winId())
                screenshot.save(screenshot_path)
            
            QMessageBox.information(self, "Screenshot Saved", f"Screenshot saved to:\n{screenshot_path}")
    



class PreviousNightsWidget(QWidget):
    """Historical session snapshots browser."""
    
    def __init__(self, data_manager):
        super().__init__()
        self.data_manager = data_manager
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        title_label = QLabel("📅 PREVIOUS NIGHTS")
        title_label.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title_label.setStyleSheet(f"color: {CyberpunkTheme.PRIMARY_BLUE.name()};")
        layout.addWidget(title_label)
        
        # Session list
        self.sessions_list_label = QLabel("No historical sessions found...")
        self.sessions_list_label.setStyleSheet(f"color: {CyberpunkTheme.MEDIUM_TEXT.name()}; padding: 10px;")
        layout.addWidget(self.sessions_list_label)
    
    def load_sessions(self):
        """Load historical session data."""
        # Get history directory
        history_dir = self.data_manager.get_history_dir()
        
        if not history_dir.exists():
            return
        
        # List sessions (JSON files)
        import os
        sessions = []
        for filename in sorted(history_dir.glob("*.json")):
            try:
                with open(filename, 'r') as f:
                    session_data = json.load(f)
                    sessions.append({
                        'name': filename.stem,
                        'data': session_data
                    })
            except (json.JSONDecodeError, IOError):
                continue
        
        if not sessions:
            self.sessions_list_label.setText("No historical sessions found.")
            return
        
        # Display first 10 sessions
        display_text = "Historical Sessions:\n\n"
        for i, session in enumerate(sessions[:10]):
            total_revenue = session['data'].get('total_revenue', 0)
            gamba_rolls = session['data'].get('gamba_rolls', 0)
            display_text += f"{i+1}. {session['name']}: Revenue: {total_revenue:,} gil, Gamba Rolls: {gamba_rolls}\n"
        
        self.sessions_list_label.setText(display_text)
    



class SettingsWidget(QWidget):
    """Configuration and settings management."""
    
    def __init__(self, data_manager):
        super().__init__()
        self.data_manager = data_manager
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        title_label = QLabel("⚙️ SETTINGS")
        title_label.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title_label.setStyleSheet(f"color: {CyberpunkTheme.PRIMARY_PURPLE.name()};")
        layout.addWidget(title_label)
        
        # Drink menu management
        drinks_group = QGroupBox("🍹 DRINK MENU MANAGEMENT")
        drinks_layout = QVBoxLayout(drinks_group)
        
        self.drinks_list = QListWidget()
        drinks_layout.addWidget(self.drinks_list)
        layout.addWidget(drinks_group)
        
        # Gamba settings
        gamba_group = QGroupBox("🎰 GAMBA SETTINGS")
        gamba_layout = QVBoxLayout(gamba_group)
        
        roll_cost_input = QLineEdit()
        roll_cost_input.setPlaceholderText("Roll cost (default: 50,000)...")
        
        jackpot_base_input = QLineEdit()
        jackpot_base_input.setPlaceholderText("Jackpot base value (default: 1,000,000)...")
        
        gamba_layout.addWidget(QLabel("Roll Cost:"))
        gamba_layout.addWidget(roll_cost_input)
        gamba_layout.addWidget(QLabel("Jackpot Base Value:"))
        gamba_layout.addWidget(jackpot_base_input)
        layout.addWidget(gamba_group)
    
    def load_drinks(self):
        """Load drink menu from data."""
        # TODO: Implement drink loading
        pass


class NoSleepClubApp(QMainWindow):
    """Main application window."""
    
    def __init__(self, data_manager=None):
        super().__init__()
        self.data_manager = data_manager or DataManager(DEFAULT_DATA_FILE)
        self.event_logger = EventLogger(self.data_manager)
        self.gamba_engine = GambaEngine(self.data_manager)
        self.pos_manager = POSManager(self.data_manager)
        
        # Initialize UI
        self.init_ui()
    
    def init_ui(self):
        # Set window properties
        self.setWindowTitle(APP_NAME)
        self.setMinimumSize(1200, 800)
        
        # Apply cyberpunk theme
        self.setStyleSheet(CyberpunkTheme.get_stylesheet())
        
        # Create central widget with sidebar + content area
        central_widget = QWidget()
        main_layout = QHBoxLayout(central_widget)
        
        # Left sidebar navigation
        sidebar_width = 250
        sidebar = QFrame()
        sidebar.setStyleSheet(f"background-color: {CyberpunkTheme.PANEL_BG.name()}; border-right: 2px solid {CyberpunkTheme.PRIMARY_PURPLE.name()};")
        sidebar_layout = QVBoxLayout(sidebar)
        
        # Navigation items
        nav_items = [
            ("📊 Dashboard", "dashboard"),
            ("🍸 Bartending / POS", "pos"),
            ("🎰 Gamba", "gamba"),
            ("📋 Audit", "audit"),
            ("📅 Previous Nights", "previous_nights"),
        ]
        
        for icon, tab_id in nav_items:
            btn = QPushButton(icon)
            btn.setCheckable(True)
            btn.setChecked(tab_id == "dashboard")  # Default selected
            # Connect button click to widget switching
            btn.clicked.connect(lambda checked, id=tab_id: self.display_widget(id))
            
            # Style as proper clickable buttons with hover effects
            btn.setStyleSheet("""
                QPushButton {
                    background-color: qlineargradient(
                        x1: 0, y1: 0,
                        x2: 0, y2: 1,
                        stop: 0 {color: #ffffff},
                        stop: 1 {color: #cccccc}
                    );
                    color: white;
                    border: 2px solid rgba(138, 43, 226, 0.5);
                    border-radius: 8px;
                    padding: 6px 12px;  /* Even narrower */
                    font-size: 12px;
                    font-weight: bold;
                    text-align: center;
                    min-width: 120px;   /* Much narrower */
                }
                QPushButton:hover {
                    background-color: qlineargradient(
                        x1: 0, y1: 0,
                        x2: 0, y2: 1,
                        stop: 0 {color: #ffffff},
                        stop: 1 {color: #e0e0e0}
                    );
                    border-color: rgba(138, 43, 226, 0.9);
                }
                QPushButton:checked {
                    background-color: qlineargradient(
                        x1: 0, y1: 0,
                        x2: 0, y2: 1,
                        stop: 0 {color: #ffffff},
                        stop: 1 {color: #f0e6ff}
                    );
                    border-color: rgba(138, 43, 226, 1);
                }
            """)
            sidebar_layout.addWidget(btn)
        
        # Add spacer to push settings button to bottom
        sidebar_layout.addStretch()
        
        # Settings button anchored at bottom
        settings_btn = QPushButton("⚙️ Settings")
        settings_btn.setCheckable(True)
        settings_btn.setChecked(False)
        settings_btn.clicked.connect(lambda checked: self.display_widget("settings"))
        settings_btn.setStyleSheet(btn.styleSheet())  # Same styling as others
        sidebar_layout.addWidget(settings_btn)
        
        main_layout.addWidget(sidebar)
        sidebar.setMinimumWidth(sidebar_width)
        
        # Content area - removed QTabWidget, using direct widget switching
        content_widget = QWidget()
        self.content_widget = content_widget  # Fixed: store as instance attribute
        content_layout = QVBoxLayout(content_widget)
        
        self.current_content = None  # Track current displayed widget
        
        main_layout.addWidget(content_widget)
        
        self.setCentralWidget(central_widget)
        
        # Initialize content area
        self.init_content_area()
    
    def init_content_area(self):
        """Initialize widgets and set up sidebar button click handlers."""
        nav_items = [
            ("📊 Dashboard", "dashboard", DashboardWidget, [self.data_manager]),
            ("🍸 Bartending / POS", "pos", POSWidget, [self.pos_manager, self.data_manager]),
            ("🎰 Gamba", "gamba", GambaWidget, [self.gamba_engine, self.data_manager]),
            ("📋 Audit", "audit", AuditWidget, [self.event_logger, self.data_manager]),
            ("📅 Previous Nights", "previous_nights", PreviousNightsWidget, [self.data_manager]),
            ("⚙️ Settings", "settings", SettingsWidget, [self.data_manager]),
        ]
        
        # Create widgets
        self.widgets = {}
        for icon, tab_id, widget_class, args in nav_items:
            widget = widget_class(*args)
            self.widgets[tab_id] = widget
        
        # Display first widget (Dashboard)
        self.display_widget("dashboard")
    
    def display_widget(self, tab_id):
        """Display a specific widget based on sidebar button click."""
        if tab_id in self.widgets:
            content_layout = self.content_widget.layout()
            # Remove existing widgets without deleting them
            while content_layout.count():
                child = content_layout.takeAt(0)
                if child.widget():
                    # Don't delete - just let PyQt handle cleanup naturally
                    pass  # widget will be cleaned up when app closes or replaced
            content_layout.addWidget(self.widgets[tab_id])
    

    
    def resizeEvent(self, event):
        """Handle window resize for responsive layout."""
        super().resizeEvent(event)
        # TODO: Implement responsive adjustments


def main():
    """Application entry point."""
    print("="*60)
    print(f"{APP_NAME} - Starting Application")
    print("="*60)
    
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    
    # Create and show main window
    window = NoSleepClubApp()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
