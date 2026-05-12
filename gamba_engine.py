"""
No Sleep Club - Gamba Engine
Gambling system with jackpot mechanics.
"""
import random
from datetime import datetime

class GambaEngine:
    """Gamba gambling engine with jackpot logic."""
    
    def __init__(self, data_manager):
        self.data_manager = data_manager
        self.roll_cost = 50000  # Default roll cost
        self.jackpot_base = 1000000  # Default jackpot base
        self.current_jackpot = 1000000
        
    def set_roll_cost(self, cost):
        """Set the roll cost."""
        self.roll_cost = int(cost)
    
    def set_jackpot_base(self, base_value):
        """Set the base jackpot value."""
        self.jackpot_base = float(base_value)
    
    def get_current_jackpot(self):
        """Get current jackpot amount."""
        return self.current_jackpot
    
    def roll_dice(self, player_name, num_rolls):
        """Process a batch of dice rolls."""
        results = []
        for i in range(num_rolls):
            # Roll 1-6 (simulating d6)
            result = random.randint(1, 6)
            
            entry = {
                "timestamp": datetime.now().isoformat(),
                "player": player_name,
                "roll": result,
                "cost": self.roll_cost
            }
            results.append(entry)
        
        return results
    
    def process_roll_results(self, roll_values):
        """Process manually entered roll results."""
        results = []
        for value in roll_values:
            try:
                roll_value = int(value.strip())
                entry = {
                    "timestamp": datetime.now().isoformat(),
                    "roll_value": roll_value,
                    "is_jackpot_roll": roll_value == 69
                }
                results.append(entry)
            except ValueError:
                pass  # Skip invalid entries
        
        return results
    
    def check_jackpot_win(self, roll_value):
        """Check if a roll is a jackpot winner."""
        return roll_value == 69
    
    def handle_jackpot_win(self, player_name, jackpot_amount):
        """Handle jackpot win event."""
        # Generate yell command
        yell_command = f"/yell {player_name} just rolled a JACKPOT! Won ${jackpoint_amount:,} gil!"
        
        return yell_command
    
    def reset_jackpot(self):
        """Reset jackpot to base value."""
        self.current_jackpot = self.jackpot_base
    
    def get_history(self, limit=100):
        """Get roll history from data manager."""
        return self.data_manager.get_historical_nights()
