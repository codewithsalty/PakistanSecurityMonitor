"""
Pakistan Security Monitor - Streamlit Cloud Entry Point

This is the main entry point for the Pakistan Security Monitor application
when deployed on Streamlit Cloud.
"""

import sys
import os

# Add the src directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

# Import and run the main dashboard
from ui.advanced_dashboard import main

# Execute the main function directly for Streamlit Cloud
main()