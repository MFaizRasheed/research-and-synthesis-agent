"""Research and Synthesis Agent.

This package provides tools for automated research and report synthesis.
"""

import sys
from pathlib import Path

# Ensure the project root is in sys.path for imports to work
# from any directory where the main script is run
_PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))