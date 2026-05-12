"""
No Sleep Club - Main Entry Point
Run this file to start the application.
"""
import sys
from pathlib import Path

# Add package directory to path
pkg_dir = Path(__file__).parent
sys.path.insert(0, str(pkg_dir))

# Import and run main function
from app import main

if __name__ == "__main__":
    main()
