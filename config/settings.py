import os

# Base directory of the project
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Default path to the merged CSV file
CSV_PATH = os.path.join(BASE_DIR, 'output', 'merged.csv')
