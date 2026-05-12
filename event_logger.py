"""
No Sleep Club - Event Logger
Centralized event logging pipeline for audit consistency.
"""
from datetime import datetime
import json
from pathlib import Path

class EventLogger:
    """Event logging system with append-only audit trail."""
    
    def __init__(self, data_manager):
        self.data_manager = data_manager
        self.event_file = Path(__file__).parent / "events.json"
        self.events = []
        self.load_events()
    
    def load_events(self):
        """Load existing events from file."""
        try:
            if self.event_file.exists():
                with open(self.event_file, 'r') as f:
                    self.events = json.load(f)
        except Exception as e:
            print(f"Warning: Could not load events: {e}")
    
    def log_event(self, event_type, details):
        """Log an event to the audit trail."""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type,
            "details": str(details)
        }
        self.events.append(entry)
        self.save_events()
    
    def save_events(self):
        """Save events to file."""
        try:
            with open(self.event_file, 'w') as f:
                json.dump(self.events[-1000:], f)  # Keep last 1000 events
        except Exception as e:
            print(f"Error saving events: {e}")
    
    def get_events(self, limit=50):
        """Get recent events."""
        return self.events[-limit:]
    
    # Event type constants
    DRINK_SOLD = "DRINK_SOLD"
    GAMBA_ROLL = "GAMBA_ROLL"
    JACKPOT_WIN = "JACKPOT_WIN"
    SHIFT_START = "SHIFT_START"
    SHIFT_END = "SHIFT_END"
    BAR_BUYOUT = "BAR_BUYOUT"
    SETTINGS_CHANGED = "SETTINGS_CHANGED"
