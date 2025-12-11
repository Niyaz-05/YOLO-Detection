"""
Configuration file for Smart Video Analyzer
"""
import os

# YOLO Configuration
YOLO_MODEL = "yolov8n.pt"  # Options: yolov8n.pt, yolov8s.pt, yolov8m.pt, yolov8l.pt, yolov8x.pt
CONFIDENCE_THRESHOLD = 0.3
DEVICE = "cpu"  # "cpu" or "cuda" if GPU available

# Video Processing Configuration
MIN_SEGMENT_DURATION = 0.5  # Minimum segment duration in seconds (to avoid very short clips)
FRAME_SKIP = 1  # Process every Nth frame (1 = all frames, 2 = every other frame, etc.)

# Output Configuration
OUTPUT_DIR = "output"
DETECTIONS_CSV = "detections.csv"
FINAL_VIDEO = "final_output.mp4"
FRAMES_DIR = "frames_with_objects"
LOG_FILE = "processing.log"

# Upload Configuration (Optional)
UPLOAD_ENABLED = False
UPLOAD_TYPE = "local"  # "local", "ftp", "http"
UPLOAD_PATH = ""  # Local folder path, FTP URL, or HTTP endpoint
FTP_USERNAME = ""
FTP_PASSWORD = ""
HTTP_ENDPOINT = ""

# GUI Configuration
GUI_THEME = "default"
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600

