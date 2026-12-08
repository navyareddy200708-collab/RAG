import os
from pathlib import Path

# Base Paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DOCS_DIR = DATA_DIR / "documents"
VECTORS_DIR = DATA_DIR / "vectors"
METADATA_DIR = DATA_DIR / "metadata"
DB_PATH = METADATA_DIR / "sahayak_meta.db"
VECTOR_INDEX_PATH = VECTORS_DIR / "index.json"

# Ensure runtime directories exist
for path in [DOCS_DIR, VECTORS_DIR, METADATA_DIR]:
    path.mkdir(parents=True, exist_ok=True)

# Application Theme Palette
THEME = {
    "bg": "#F7F5EF",
    "paper": "#FFFFFF",
    "midnight": "#17243A",
    "sage": "#879783",
    "burnt_orange": "#C77B4A",
    "soft_grey": "#EAE8E1",
    "text_dark": "#17243A",
    "text_muted": "#5C6A79",
    "border": "#D8D4C8"
}

# Standard Default Knowledge Library Folders
DEFAULT_CATEGORIES = [
    "Intellectual Property Rights",
    "Patent Regulations",
    "Copyright Laws",
    "Trademark Guidelines",
    "Industrial Designs",
    "Government Policies",
    "International Regulations",
    "Other Documents"
]

# Chunking Parameters
DEFAULT_CHUNK_SIZE = 600
DEFAULT_CHUNK_OVERLAP = 100
DEFAULT_TOP_K = 4
