import os

# Database & Storage Config
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "mnemo_asl.sqlite")
VIDEOS_DIR = os.path.join(DATA_DIR, "videos")
THUMBNAILS_DIR = os.path.join(DATA_DIR, "thumbnails")

# Session Metadata Config
TITLE = "ASL Alphabet Practice"
UNIT = "Unit 1: Basics"
LOCATION_LABEL = "Home Office"

# Video Capture Settings (Optimized for ASL & RTX Pro 6000)
FPS = 6.0
RESOLUTION_WIDTH = 854
RESOLUTION_HEIGHT = 480
START_QUADRANT = 20  # Starting Dominic System index (BO = Barack Obama)
