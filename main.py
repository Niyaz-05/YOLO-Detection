"""
Main entry point for Smart Video Analyzer
Command-line interface
"""
import os
import sys
import argparse
from pathlib import Path
import logging

from utils import setup_logging, validate_video, get_output_path, ensure_dir
from detect import VideoDetector
from trim_video import VideoTrimmer
from upload import VideoUploader
import config

logger = None


def process_video(video_path, output_dir=None, confidence=None, save_frames=False, 
                 frame_skip=None, upload_enabled=False):
    """
    Main processing function
    Args:
        video_path: Path to input video
        output_dir: Output directory (default: config.OUTPUT_DIR)
        confidence: Confidence threshold (default: config.CONFIDENCE_THRESHOLD)
        save_frames: Save frames with detections (default: False)
        frame_skip: Process every Nth frame (default: config.FRAME_SKIP)
        upload_enabled: Enable upload after processing (default: False)
    """
    global logger
    logger = setup_logging()
    
    logger.info("=" * 60)
    logger.info("Smart Video Analyzer - Starting Processing")
    logger.info("=" * 60)
    
    # Validate video
    is_valid, message = validate_video(video_path)
    if not is_valid:
        logger.error(f"Video validation failed: {message}")
        return False
    
    logger.info(f"Input video: {video_path}")
    logger.info(f"Validation: {message}")
    
    # Setup output directory
    if output_dir is None:
        output_dir = config.OUTPUT_DIR
    ensure_dir(output_dir)
    logger.info(f"Output directory: {output_dir}")
    
    # Initialize detector
    try:
        detector = VideoDetector(
            confidence_threshold=confidence or config.CONFIDENCE_THRESHOLD,
            device=config.DEVICE
        )
    except Exception as e:
        logger.error(f"Failed to initialize detector: {e}")
        return False
    
    # Run detection
    try:
        logger.info("Starting object detection...")
        results = detector.detect_video(
            video_path,
            output_dir=output_dir,
            save_frames=save_frames,
            frame_skip=frame_skip or config.FRAME_SKIP
        )
        
        segments = results['segments']
        detections_df = results['detections']
        video_info = results['video_info']
        
        logger.info(f"Detection complete. Found {len(segments)} segments with objects")
        
        if not segments:
            logger.warning("No objects detected in video. No output video will be created.")
            # Still save CSV if there are any detections
            if not detections_df.empty:
                csv_path = get_output_path(video_path, output_dir, config.DETECTIONS_CSV)
                detector.save_detections_csv(detections_df, csv_path)
            return False
        
    except Exception as e:
        logger.error(f"Detection failed: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return False
    
    # Save detections CSV
    try:
        csv_path = get_output_path(video_path, output_dir, config.DETECTIONS_CSV)
        detector.save_detections_csv(detections_df, csv_path)
        logger.info(f"Detections CSV saved: {csv_path}")
    except Exception as e:
        logger.error(f"Failed to save CSV: {e}")
    
    # Trim and merge video
    try:
        logger.info("Starting video trimming...")
        trimmer = VideoTrimmer(use_ffmpeg=True)
        final_video_path = trimmer.trim_segments(
            video_path,
            segments,
            output_dir,
            video_info
        )
        
        if not final_video_path or not os.path.exists(final_video_path):
            logger.error("Failed to create final video")
            return False
        
        logger.info(f"Final video created: {final_video_path}")
        
    except Exception as e:
        logger.error(f"Video trimming failed: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return False
    
    # Upload if enabled
    if upload_enabled and config.UPLOAD_ENABLED:
        try:
            logger.info("Starting upload...")
            uploader = VideoUploader()
            if uploader.upload(final_video_path):
                logger.info("Upload successful")
            else:
                logger.warning("Upload failed")
        except Exception as e:
            logger.error(f"Upload error: {e}")
    
    logger.info("=" * 60)
    logger.info("Processing Complete!")
    logger.info("=" * 60)
    logger.info(f"Output directory: {os.path.abspath(output_dir)}")
    logger.info(f"Final video: {final_video_path}")
    logger.info(f"Detections CSV: {csv_path}")
    
    return True


def main():
    """Command-line interface"""
    parser = argparse.ArgumentParser(
        description="Smart Video Analyzer - Automatic Object Detection and Video Trimming"
    )
    parser.add_argument(
        'video',
        type=str,
        help='Path to input video file'
    )
    parser.add_argument(
        '-o', '--output',
        type=str,
        default=None,
        help=f'Output directory (default: {config.OUTPUT_DIR})'
    )
    parser.add_argument(
        '-c', '--confidence',
        type=float,
        default=None,
        help=f'Confidence threshold (default: {config.CONFIDENCE_THRESHOLD})'
    )
    parser.add_argument(
        '-s', '--save-frames',
        action='store_true',
        help='Save frames with detections'
    )
    parser.add_argument(
        '--frame-skip',
        type=int,
        default=None,
        help=f'Process every Nth frame (default: {config.FRAME_SKIP})'
    )
    parser.add_argument(
        '-u', '--upload',
        action='store_true',
        help='Upload final video (if configured)'
    )
    parser.add_argument(
        '--model',
        type=str,
        default=None,
        help=f'YOLO model path (default: {config.YOLO_MODEL})'
    )
    
    args = parser.parse_args()
    
    # Update config if model specified
    if args.model:
        config.YOLO_MODEL = args.model
    
    # Process video
    success = process_video(
        video_path=args.video,
        output_dir=args.output,
        confidence=args.confidence,
        save_frames=args.save_frames,
        frame_skip=args.frame_skip,
        upload_enabled=args.upload
    )
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()

