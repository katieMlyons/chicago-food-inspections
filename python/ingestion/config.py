from pathlib import Path

# Project directories
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"

# Data files
INSPECTIONS_PATH = RAW_DATA_DIR / "inspections.json"
CHECKPOINT_PATH = RAW_DATA_DIR / "checkpoint.json"

# Chicago Food Inspections API
API_URL = "https://data.cityofchicago.org/resource/4ijn-s7e5.json"

# API request settings
PAGE_SIZE = 1000
REQUEST_TIMEOUT = 30