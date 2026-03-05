import os
from pathlib import Path

# Paths
APP_DIR = Path.home() / ".nsfw_isolator"
VAULT_DIR = APP_DIR / "vault"
LOGS_DIR = APP_DIR / "logs"

# Create directories if they don't exist
APP_DIR.mkdir(parents=True, exist_ok=True)
VAULT_DIR.mkdir(parents=True, exist_ok=True)
LOGS_DIR.mkdir(parents=True, exist_ok=True)

# Image classification configuration
CONFIDENCE_THRESHOLD = 0.85  # Confidence required to classify as NSFW
DRY_RUN = True  # If true, only logs matches without moving them

# Supported image extensions
SUPPORTED_IMAGE_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff"
}

# Supported video extensions (optional, requires frame extraction)
SUPPORTED_VIDEO_EXTENSIONS = {
    ".mp4", ".mov", ".avi", ".mkv", ".webm"
}
