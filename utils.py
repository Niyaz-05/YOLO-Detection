"""
Utility functions for Smart Video Analyzer
"""
import os
import logging
from datetime import timedelta
from pathlib import Path
import cv2


def setup_logging(log_file="processing.log"):
    """Setup logging configuration"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)


def ensure_dir(directory):
    """Create directory if it doesn't exist"""
    Path(directory).mkdir(parents=True, exist_ok=True)
    return directory


def get_video_info(video_path):
    """
    Get video information (FPS, resolution, codec, duration)
    Returns: dict with fps, width, height, codec, frame_count, duration
    """
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"Video file not found: {video_path}")
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError(f"Cannot open video file: {video_path}")
    
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = frame_count / fps if fps > 0 else 0
    
    # Get codec
    fourcc = int(cap.get(cv2.CAP_PROP_FOURCC))
    codec = "".join([chr((fourcc >> 8 * i) & 0xFF) for i in range(4)])
    
    cap.release()
    
    return {
        "fps": fps,
        "width": width,
        "height": height,
        "codec": codec,
        "frame_count": frame_count,
        "duration": duration
    }


def validate_video(video_path):
    """Validate video file"""
    if not os.path.exists(video_path):
        return False, f"File not found: {video_path}"
    
    if not video_path.lower().endswith(('.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv')):
        return False, "Unsupported video format. Supported: .mp4, .avi, .mov, .mkv, .flv, .wmv"
    
    try:
        info = get_video_info(video_path)
        if info["fps"] <= 0:
            return False, "Invalid video: FPS is 0 or negative"
        if info["width"] <= 0 or info["height"] <= 0:
            return False, "Invalid video: Invalid resolution"
        return True, "Video is valid"
    except Exception as e:
        return False, f"Error validating video: {str(e)}"


def frame_to_timestamp(frame_number, fps):
    """Convert frame number to timestamp (HH:MM:SS.mmm)"""
    seconds = frame_number / fps
    td = timedelta(seconds=seconds)
    total_seconds = int(td.total_seconds())
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    secs = total_seconds % 60
    milliseconds = int((seconds - total_seconds) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}.{milliseconds:03d}"


def timestamp_to_seconds(timestamp):
    """Convert timestamp string (HH:MM:SS.mmm) to seconds"""
    parts = timestamp.split(':')
    if len(parts) == 3:
        hours = int(parts[0])
        minutes = int(parts[1])
        sec_parts = parts[2].split('.')
        seconds = int(sec_parts[0])
        milliseconds = int(sec_parts[1]) if len(sec_parts) > 1 else 0
        return hours * 3600 + minutes * 60 + seconds + milliseconds / 1000.0
    return 0.0


def format_duration(seconds):
    """Format duration in seconds to readable string"""
    td = timedelta(seconds=seconds)
    total_seconds = int(td.total_seconds())
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    secs = total_seconds % 60
    if hours > 0:
        return f"{hours}h {minutes}m {secs}s"
    elif minutes > 0:
        return f"{minutes}m {secs}s"
    else:
        return f"{secs}s"


def get_output_path(input_path, output_dir, filename):
    """Generate output file path"""
    ensure_dir(output_dir)
    return os.path.join(output_dir, filename)


def merge_segments(segment_files, output_path, fps, width, height):
    """
    Merge video segments using OpenCV
    Args:
        segment_files: List of segment file paths
        output_path: Output video path
        fps: Frames per second
        width: Video width
        height: Video height
    """
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    for segment_file in segment_files:
        if not os.path.exists(segment_file):
            continue
        cap = cv2.VideoCapture(segment_file)
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            out.write(frame)
        cap.release()
    
    out.release()

