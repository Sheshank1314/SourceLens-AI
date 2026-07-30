import sys
import os

# Add the project root to the PYTHONPATH so pytest can find the `app` module
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
