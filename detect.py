"""
YOLO Detection Module for Smart Video Analyzer
"""
import cv2
import pandas as pd
import numpy as np
from pathlib import Path
from ultralytics import YOLO
import logging
from utils import frame_to_timestamp, ensure_dir
import config

logger = logging.getLogger(__name__)


class VideoDetector:
    """YOLO-based video object detector"""
    
    def __init__(self, model_path=None, confidence_threshold=None, device=None):
        """
        Initialize detector
        Args:
            model_path: Path to YOLO model file (default: config.YOLO_MODEL)
            confidence_threshold: Detection confidence threshold (default: config.CONFIDENCE_THRESHOLD)
            device: Device to use ('cpu' or 'cuda') (default: config.DEVICE)
        """
        self.model_path = model_path or config.YOLO_MODEL
        self.confidence_threshold = confidence_threshold or config.CONFIDENCE_THRESHOLD
        self.device = device or config.DEVICE
        
        logger.info(f"Loading YOLO model: {self.model_path}")
        try:
            self.model = YOLO(self.model_path)
            logger.info(f"Model loaded successfully on {self.device}")
        except Exception as e:
            logger.error(f"Failed to load YOLO model: {e}")
            raise
    
    def detect_video(self, video_path, output_dir=None, save_frames=False, frame_skip=1):
        """
        Detect objects in video frame by frame
        Args:
            video_path: Path to input video
            output_dir: Directory to save outputs
            save_frames: Whether to save frames with detections
            frame_skip: Process every Nth frame (1 = all frames)
        Returns:
            dict with 'segments' (list of time ranges), 'detections' (DataFrame), 'frames_with_objects' (set)
        """
        logger.info(f"Starting detection on video: {video_path}")
        
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError(f"Cannot open video: {video_path}")
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        logger.info(f"Video info: {total_frames} frames, {fps} FPS, {width}x{height}")
        
        detections_list = []
        frames_with_objects = set()
        frame_number = 0
        
        if save_frames and output_dir:
            frames_dir = Path(output_dir) / config.FRAMES_DIR
            ensure_dir(str(frames_dir))
        
        logger.info("Processing frames...")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Skip frames if frame_skip > 1
            if frame_number % frame_skip != 0:
                frame_number += 1
                continue
            
            # Run detection
            results = self.model(frame, conf=self.confidence_threshold, device=self.device, verbose=False)
            
            # Process results
            frame_with_boxes = None
            has_detections = False
            if save_frames and output_dir:
                frame_with_boxes = frame.copy()
            
            for result in results:
                boxes = result.boxes
                if len(boxes) > 0:
                    has_detections = True
                    frames_with_objects.add(frame_number)
                    
                    # Process each detection
                    for box in boxes:
                        # Get box coordinates and info
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        conf = float(box.conf[0])
                        cls = int(box.cls[0])
                        label = self.model.names[cls]
                        
                        # Record detection to CSV (always)
                        timestamp = frame_to_timestamp(frame_number, fps)
                        detections_list.append({
                            'frame': frame_number,
                            'timestamp': timestamp,
                            'label': label,
                            'confidence': conf,
                            'x1': float(x1),
                            'y1': float(y1),
                            'x2': float(x2),
                            'y2': float(y2)
                        })
                        
                        # Draw bounding box on frame if saving frames
                        if frame_with_boxes is not None:
                            # Use blue color like in the example image (BGR format)
                            color = (255, 0, 0)  # Blue
                            thickness = 2
                            
                            # Draw rectangle
                            cv2.rectangle(frame_with_boxes, (int(x1), int(y1)), (int(x2), int(y2)), color, thickness)
                            
                            # Prepare label text with confidence
                            label_text = f"{label} {conf:.2f}"
                            
                            # Get text size for background
                            font = cv2.FONT_HERSHEY_SIMPLEX
                            font_scale = 0.6
                            font_thickness = 2
                            (text_width, text_height), baseline = cv2.getTextSize(label_text, font, font_scale, font_thickness)
                            
                            # Draw text background
                            cv2.rectangle(frame_with_boxes, 
                                        (int(x1), int(y1) - text_height - 10),
                                        (int(x1) + text_width, int(y1)),
                                        color, -1)
                            
                            # Draw text
                            cv2.putText(frame_with_boxes, label_text,
                                       (int(x1), int(y1) - 5),
                                       font, font_scale, (255, 255, 255), font_thickness)
            
            # Save frame with detections if requested
            if frame_with_boxes is not None and has_detections:
                frame_path = frames_dir / f"frame_{frame_number:06d}.jpg"
                cv2.imwrite(str(frame_path), frame_with_boxes)
            
            frame_number += 1
            
            if frame_number % 100 == 0:
                logger.info(f"Processed {frame_number}/{total_frames} frames")
        
        cap.release()
        logger.info(f"Detection complete. Found objects in {len(frames_with_objects)} frames")
        
        # Create DataFrame
        detections_df = pd.DataFrame(detections_list)
        
        # Find continuous segments
        segments = self._find_segments(frames_with_objects, fps, frame_skip)
        
        return {
            'segments': segments,
            'detections': detections_df,
            'frames_with_objects': frames_with_objects,
            'video_info': {
                'fps': fps,
                'width': width,
                'height': height,
                'total_frames': total_frames
            }
        }
    
    def _find_segments(self, frames_with_objects, fps, frame_skip):
        """
        Find continuous segments where objects are detected
        Args:
            frames_with_objects: Set of frame numbers with detections
            fps: Frames per second
            frame_skip: Frame skip value
        Returns:
            List of tuples (start_time, end_time) in seconds
        """
        if not frames_with_objects:
            return []
        
        sorted_frames = sorted(frames_with_objects)
        segments = []
        start_frame = sorted_frames[0]
        end_frame = sorted_frames[0]
        
        for i in range(1, len(sorted_frames)):
            # Check if frames are continuous (within frame_skip * 2 to account for skipped frames)
            if sorted_frames[i] - sorted_frames[i-1] <= frame_skip * 2:
                end_frame = sorted_frames[i]
            else:
                # End of segment
                start_time = start_frame / fps
                end_time = (end_frame + 1) / fps  # Add 1 frame to include the last frame
                segments.append((start_time, end_time))
                start_frame = sorted_frames[i]
                end_frame = sorted_frames[i]
        
        # Add last segment
        start_time = start_frame / fps
        end_time = (end_frame + 1) / fps
        segments.append((start_time, end_time))
        
        # Merge segments that are very close together
        merged_segments = []
        min_gap = config.MIN_SEGMENT_DURATION  # Minimum gap between segments to merge
        
        for start, end in segments:
            if merged_segments:
                last_start, last_end = merged_segments[-1]
                if start - last_end < min_gap:
                    # Merge with previous segment
                    merged_segments[-1] = (last_start, end)
                else:
                    merged_segments.append((start, end))
            else:
                merged_segments.append((start, end))
        
        # Filter out segments shorter than MIN_SEGMENT_DURATION
        filtered_segments = [(s, e) for s, e in merged_segments if (e - s) >= config.MIN_SEGMENT_DURATION]
        
        logger.info(f"Found {len(filtered_segments)} segments with detections")
        return filtered_segments
    
    def save_detections_csv(self, detections_df, output_path):
        """Save detections to CSV file"""
        if detections_df.empty:
            logger.warning("No detections to save")
            return
        
        detections_df.to_csv(output_path, index=False)
        logger.info(f"Detections saved to {output_path}")

