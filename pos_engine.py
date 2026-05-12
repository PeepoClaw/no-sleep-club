"""
No Sleep Club - POS Engine
Point of Sale system with bartender shift tracking.
"""
from datetime import datetime

class Drink:
    """Drink menu item."""
    def __init__(self, name, price):
        self.name = name
        self.price = float(price)
    
    def __repr__(self):
        return f"Drink({self.name}, ${self.price:,})"

class POSManager:
    """POS operations manager for drink sales and bartender shifts."""
    
    def __init__(self, data_manager):
        self.data_manager = data_manager
        self.current_bartender = None
        self.starting_gil = 0
        self.ending_gil = 0
        self.bar_buyout_active = False
        
    def set_bartender(self, name):
        """Set current bartender for shift."""
        self.current_bartender = name
    
    def set_shift_start(self, gil_amount):
        """Record shift starting gil."""
        self.starting_gil = float(gil_amount)
    
    def set_shift_end(self, gil_amount):
        """Record shift ending gil."""
        self.ending_gil = float(gil_amount)
    
    def get_sales_summary(self):
        """Get sales summary for current shift."""
        return {
            "total_revenue": 0.0,
            "drinks_sold": 0,
            "active_shift": self.current_bartender is not None
        }
    
    def record_drink_sale(self, drink_name, quantity, price):
        """Record a drink sale."""
        # Apply bar buyout if active (0 gil entries)
        effective_price = 0.0 if self.bar_buyout_active else float(price)
        
        entry = {
            "timestamp": datetime.now().isoformat(),
            "bartender": self.current_bartender,
            "drink": drink_name,
            "quantity": int(quantity),
            "price": effective_price,
            "bar_buyout": self.bar_buyout_active
        }
        
        # Log to data manager and event logger
        self.data_manager.record_sale(drink_name, quantity, effective_price, self.current_bartender)
        return entry
    
    def activate_bar_buyout(self):
        """Activate bar buyout mode."""
        self.bar_buyout_active = True
    
    def deactivate_bar_buyout(self):
        """Deactivate bar buyout mode."""
        self.bar_buyout_active = False
    
    def get_shift_stats(self):
        """Get current shift statistics."""
        return {
            "bartender": self.current_bartender,
            "starting_gil": self.starting_gil,
            "ending_gil": self.ending_gil,
            "gil_earned": self.ending_gil - self.starting_gil
        }
