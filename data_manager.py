"""
No Sleep Club - JSON Data Manager
Handles all data persistence with autosave and crash recovery.
"""
import json
from datetime import datetime
from pathlib import Path

class DataManager:
    """Centralized data management with real-time autosave."""
    
    def __init__(self, data_file=None):
        self.data_file = data_file or Path(__file__).parent / "data.json"
        self.data = {
            "drinks": [],
            "bartender_sessions": [],
            "sales_logs": [],
            "gamba_rolls": [],
            "jackpot_state": {
                "current": 1000000,
                "base": 1000000,
                "house_earnings": 0
            },
            "audit_logs": [],
            "historical_nights": []
        }
        self.load()
    
    def load(self):
        """Load data from file with crash recovery."""
        try:
            if self.data_file.exists():
                with open(self.data_file, 'r') as f:
                    loaded_data = json.load(f)
                    # Merge with defaults for missing fields
                    self.data.update({k: v for k, v in loaded_data.items() 
                                    if k in self.data and isinstance(v, (dict, list))})
        except Exception as e:
            print(f"Warning: Could not load data file: {e}")
    
    def save(self):
        """Save data to file with autosave."""
        try:
            self.data_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.data_file, 'w') as f:
                json.dump(self.data, f, indent=2, default=str)
        except Exception as e:
            print(f"Error saving data: {e}")
    
    def add_drink(self, name, price):
        """Add a drink to the menu."""
        self.data["drinks"].append({"name": name, "price": float(price)})
        self.save()
    
    def get_drinks(self):
        """Get all drinks from menu."""
        return self.data["drinks"]
    
    def record_sale(self, drink_name, quantity, price, bartender=None):
        """Record a drink sale."""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "drink": drink_name,
            "quantity": int(quantity),
            "price": float(price),
            "bartender": bartender
        }
        self.data["sales_logs"].append(entry)
        self.save()
    
    def get_sales_summary(self):
        """Get sales summary statistics."""
        total_revenue = sum(s.get("price", 0) * s.get("quantity", 1) 
                          for s in self.data["sales_logs"])
        drinks_sold = sum(s.get("quantity", 0) for s in self.data["sales_logs"])
        return {
            "total_revenue": total_revenue,
            "drinks_sold": drinks_sold
        }
    
    def get_jackpot_state(self):
        """Get current jackpot state."""
        return self.data["jackpot_state"]
    
    def set_jackpot_base(self, base_value):
        """Set the base jackpot value."""
        self.data["jackpot_state"]["base"] = float(base_value)
        self.save()
    
    def get_audit_logs(self, limit=100):
        """Get recent audit logs."""
        return self.data["audit_logs"][-limit:]
    
    def add_audit_log(self, event_type, details):
        """Add an entry to audit log."""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type,
            "details": str(details)
        }
        self.data["audit_logs"].append(entry)
        self.save()
    
    def get_historical_nights(self):
        """Get historical session data."""
        return self.data["historical_nights"]
