"""
DailyMatch Backend Package
"""

import sys
from pathlib import Path

# Add backend to path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

__version__ = '1.0.0'