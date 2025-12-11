"""
Video Trimming Module for Smart Video Analyzer
"""
import os
import cv2
import subprocess
import logging
from pathlib import Path
from utils import ensure_dir, format_duration
import config

logger = logging.getLogger(__name__)


class VideoTrimmer:
    """Video trimming and merging utility"""
    
    def __init__(self, use_ffmpeg=True):
        """
        Initialize trimmer
        Args:
            use_ffmpeg: Use FFmpeg for trimming (faster) or OpenCV (slower but no external dependency)
        """
        self.use_ffmpeg = use_ffmpeg
        if use_ffmpeg:
            self._check_ffmpeg()
    
    def _check_ffmpeg(self):
        """Check if FFmpeg is available"""
        try:
            subprocess.run(['ffmpeg', '-version'], 
                         capture_output=True, 
                         check=True,
                         creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
            logger.info("FFmpeg is available")
        except (subprocess.CalledProcessError, FileNotFoundError):
            logger.warning("FFmpeg not found, falling back to OpenCV")
            self.use_ffmpeg = False
    
    def trim_segments(self, video_path, segments, output_dir, video_info):
        """
        Trim video segments and merge them
        Args:
            video_path: Input video path
            segments: List of (start_time, end_time) tuples in seconds
            output_dir: Output directory
            video_info: Dict with fps, width, height
        Returns:
            Path to final merged video
        """
        if not segments:
            logger.warning("No segments to trim")
            return None
        
        ensure_dir(output_dir)
        segment_files = []
        
        logger.info(f"Trimming {len(segments)} segments...")
        
        for i, (start_time, end_time) in enumerate(segments):
            logger.info(f"Segment {i+1}/{len(segments)}: {format_duration(start_time)} - {format_duration(end_time)}")
            
            segment_path = os.path.join(output_dir, f"segment_{i+1:03d}.mp4")
            
            if self.use_ffmpeg:
                self._trim_with_ffmpeg(video_path, start_time, end_time, segment_path)
            else:
                self._trim_with_opencv(video_path, start_time, end_time, segment_path, video_info)
            
            if os.path.exists(segment_path):
                segment_files.append(segment_path)
        
        if not segment_files:
            logger.error("No segments were created")
            return None
        
        # Merge segments
        final_output = os.path.join(output_dir, config.FINAL_VIDEO)
        logger.info(f"Merging {len(segment_files)} segments into final video...")
        
        if self.use_ffmpeg:
            self._merge_with_ffmpeg(segment_files, final_output)
        else:
            self._merge_with_opencv(segment_files, final_output, video_info)
        
        # Clean up segment files
        for seg_file in segment_files:
            try:
                os.remove(seg_file)
            except Exception as e:
                logger.warning(f"Could not remove segment file {seg_file}: {e}")
        
        if os.path.exists(final_output):
            logger.info(f"Final video saved to {final_output}")
            return final_output
        else:
            logger.error("Failed to create final video")
            return None
    
    def _trim_with_ffmpeg(self, video_path, start_time, end_time, output_path):
        """Trim video segment using FFmpeg"""
        duration = end_time - start_time
        
        cmd = [
            'ffmpeg',
            '-i', video_path,
            '-ss', str(start_time),
            '-t', str(duration),
            '-c', 'copy',  # Copy codec (fast, no re-encoding)
            '-avoid_negative_ts', 'make_zero',
            '-y',  # Overwrite output
            output_path
        ]
        
        try:
            subprocess.run(cmd, 
                         capture_output=True, 
                         check=True,
                         creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
        except subprocess.CalledProcessError as e:
            logger.error(f"FFmpeg trimming failed: {e.stderr.decode()}")
            # Fallback to re-encoding
            cmd = [
                'ffmpeg',
                '-i', video_path,
                '-ss', str(start_time),
                '-t', str(duration),
                '-c:v', 'libx264',
                '-c:a', 'aac',
                '-y',
                output_path
            ]
            subprocess.run(cmd, 
                         capture_output=True, 
                         check=True,
                         creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
    
    def _trim_with_opencv(self, video_path, start_time, end_time, output_path, video_info):
        """Trim video segment using OpenCV"""
        cap = cv2.VideoCapture(video_path)
        fps = video_info['fps']
        width = video_info['width']
        height = video_info['height']
        
        start_frame = int(start_time * fps)
        end_frame = int(end_time * fps)
        
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
        
        current_frame = start_frame
        while current_frame < end_frame:
            ret, frame = cap.read()
            if not ret:
                break
            out.write(frame)
            current_frame += 1
        
        cap.release()
        out.release()
    
    def _merge_with_ffmpeg(self, segment_files, output_path):
        """Merge video segments using FFmpeg"""
        # Create file list for FFmpeg concat
        list_file = output_path.replace('.mp4', '_concat.txt')
        with open(list_file, 'w') as f:
            for seg_file in segment_files:
                f.write(f"file '{os.path.abspath(seg_file)}'\n")
        
        cmd = [
            'ffmpeg',
            '-f', 'concat',
            '-safe', '0',
            '-i', list_file,
            '-c', 'copy',
            '-y',
            output_path
        ]
        
        try:
            subprocess.run(cmd, 
                         capture_output=True, 
                         check=True,
                         creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
        except subprocess.CalledProcessError as e:
            logger.error(f"FFmpeg merge failed: {e.stderr.decode()}")
            # Fallback to re-encoding
            cmd = [
                'ffmpeg',
                '-f', 'concat',
                '-safe', '0',
                '-i', list_file,
                '-c:v', 'libx264',
                '-c:a', 'aac',
                '-y',
                output_path
            ]
            subprocess.run(cmd, 
                         capture_output=True, 
                         check=True,
                         creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
        
        # Clean up list file
        try:
            os.remove(list_file)
        except:
            pass
    
    def _merge_with_opencv(self, segment_files, output_path, video_info):
        """Merge video segments using OpenCV"""
        fps = video_info['fps']
        width = video_info['width']
        height = video_info['height']
        
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        for seg_file in segment_files:
            cap = cv2.VideoCapture(seg_file)
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                out.write(frame)
            cap.release()
        
        out.release()

