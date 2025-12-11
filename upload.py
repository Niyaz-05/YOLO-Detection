"""
Upload Module for Smart Video Analyzer
"""
import os
import shutil
import logging
import ftplib
import requests
from pathlib import Path
import config

logger = logging.getLogger(__name__)


class VideoUploader:
    """Handle video uploads to local, FTP, or HTTP endpoints"""
    
    def __init__(self, upload_type=None, upload_path=None, ftp_username=None, ftp_password=None, http_endpoint=None):
        """
        Initialize uploader
        Args:
            upload_type: "local", "ftp", or "http"
            upload_path: Path/URL for upload
            ftp_username: FTP username (if upload_type is "ftp")
            ftp_password: FTP password (if upload_type is "ftp")
            http_endpoint: HTTP endpoint URL (if upload_type is "http")
        """
        self.upload_type = upload_type or config.UPLOAD_TYPE
        self.upload_path = upload_path or config.UPLOAD_PATH
        self.ftp_username = ftp_username or config.FTP_USERNAME
        self.ftp_password = ftp_password or config.FTP_PASSWORD
        self.http_endpoint = http_endpoint or config.HTTP_ENDPOINT
    
    def upload(self, file_path, max_retries=3):
        """
        Upload file based on configured type
        Args:
            file_path: Path to file to upload
            max_retries: Maximum number of retry attempts
        Returns:
            True if successful, False otherwise
        """
        if not os.path.exists(file_path):
            logger.error(f"File not found: {file_path}")
            return False
        
        for attempt in range(max_retries):
            try:
                if self.upload_type == "local":
                    return self._upload_local(file_path)
                elif self.upload_type == "ftp":
                    return self._upload_ftp(file_path)
                elif self.upload_type == "http":
                    return self._upload_http(file_path)
                else:
                    logger.warning(f"Unknown upload type: {self.upload_type}")
                    return False
            except Exception as e:
                logger.warning(f"Upload attempt {attempt + 1} failed: {e}")
                if attempt == max_retries - 1:
                    logger.error(f"Failed to upload after {max_retries} attempts")
                    return False
        
        return False
    
    def _upload_local(self, file_path):
        """Upload to local folder"""
        if not self.upload_path:
            logger.error("Local upload path not configured")
            return False
        
        os.makedirs(self.upload_path, exist_ok=True)
        filename = os.path.basename(file_path)
        dest_path = os.path.join(self.upload_path, filename)
        
        shutil.copy2(file_path, dest_path)
        logger.info(f"File copied to {dest_path}")
        return True
    
    def _upload_ftp(self, file_path):
        """Upload to FTP server"""
        if not self.upload_path or not self.ftp_username or not self.ftp_password:
            logger.error("FTP configuration incomplete")
            return False
        
        try:
            ftp = ftplib.FTP(self.upload_path)
            ftp.login(self.ftp_username, self.ftp_password)
            
            filename = os.path.basename(file_path)
            with open(file_path, 'rb') as f:
                ftp.storbinary(f'STOR {filename}', f)
            
            ftp.quit()
            logger.info(f"File uploaded to FTP: {filename}")
            return True
        except Exception as e:
            logger.error(f"FTP upload failed: {e}")
            return False
    
    def _upload_http(self, file_path):
        """Upload via HTTP POST"""
        if not self.http_endpoint:
            logger.error("HTTP endpoint not configured")
            return False
        
        try:
            filename = os.path.basename(file_path)
            with open(file_path, 'rb') as f:
                files = {'file': (filename, f, 'video/mp4')}
                response = requests.post(self.http_endpoint, files=files, timeout=300)
                response.raise_for_status()
            
            logger.info(f"File uploaded via HTTP: {filename}")
            return True
        except Exception as e:
            logger.error(f"HTTP upload failed: {e}")
            return False

