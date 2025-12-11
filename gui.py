"""
GUI Module for Smart Video Analyzer
Built with Tkinter
"""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import os
import sys
import logging
from pathlib import Path

# Import main processing function
from main import process_video
from utils import setup_logging, validate_video, format_duration
import config

logger = None


class VideoAnalyzerGUI:
    """Main GUI application"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Video Analyzer")
        self.root.geometry(f"{config.WINDOW_WIDTH}x{config.WINDOW_HEIGHT}")
        self.root.resizable(True, True)
        
        self.video_path = None
        self.output_dir = None
        self.processing = False
        
        self.setup_ui()
        self.setup_logging()
    
    def setup_logging(self):
        """Setup logging to GUI text widget"""
        global logger
        logger = setup_logging()
    
    def setup_ui(self):
        """Setup user interface"""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        
        # Title
        title_label = ttk.Label(
            main_frame,
            text="Smart Video Analyzer",
            font=("Arial", 16, "bold")
        )
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Video selection
        video_frame = ttk.LabelFrame(main_frame, text="Video Input", padding="10")
        video_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(video_frame, text="Video File:").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.video_path_var = tk.StringVar()
        self.video_entry = ttk.Entry(video_frame, textvariable=self.video_path_var, width=50)
        self.video_entry.grid(row=0, column=1, padx=5, sticky=(tk.W, tk.E))
        ttk.Button(video_frame, text="Browse", command=self.browse_video).grid(row=0, column=2, padx=5)
        
        video_frame.columnconfigure(1, weight=1)
        
        # Output directory
        output_frame = ttk.LabelFrame(main_frame, text="Output Settings", padding="10")
        output_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(output_frame, text="Output Directory:").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.output_path_var = tk.StringVar(value=config.OUTPUT_DIR)
        self.output_entry = ttk.Entry(output_frame, textvariable=self.output_path_var, width=50)
        self.output_entry.grid(row=0, column=1, padx=5, sticky=(tk.W, tk.E))
        ttk.Button(output_frame, text="Browse", command=self.browse_output).grid(row=0, column=2, padx=5)
        
        output_frame.columnconfigure(1, weight=1)
        
        # Settings
        settings_frame = ttk.LabelFrame(main_frame, text="Detection Settings", padding="10")
        settings_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(settings_frame, text="Confidence Threshold:").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.confidence_var = tk.DoubleVar(value=config.CONFIDENCE_THRESHOLD)
        confidence_spin = ttk.Spinbox(
            settings_frame,
            from_=0.1,
            to=1.0,
            increment=0.05,
            textvariable=self.confidence_var,
            width=10
        )
        confidence_spin.grid(row=0, column=1, padx=5, sticky=tk.W)
        
        ttk.Label(settings_frame, text="Frame Skip:").grid(row=0, column=2, sticky=tk.W, padx=5)
        self.frame_skip_var = tk.IntVar(value=config.FRAME_SKIP)
        frame_skip_spin = ttk.Spinbox(
            settings_frame,
            from_=1,
            to=10,
            textvariable=self.frame_skip_var,
            width=10
        )
        frame_skip_spin.grid(row=0, column=3, padx=5, sticky=tk.W)
        
        self.save_frames_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            settings_frame,
            text="Save frames with detections",
            variable=self.save_frames_var
        ).grid(row=1, column=0, columnspan=2, sticky=tk.W, padx=5, pady=5)
        
        self.upload_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            settings_frame,
            text="Upload after processing",
            variable=self.upload_var
        ).grid(row=1, column=2, columnspan=2, sticky=tk.W, padx=5, pady=5)
        
        # Progress
        progress_frame = ttk.LabelFrame(main_frame, text="Progress", padding="10")
        progress_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        self.progress_var = tk.StringVar(value="Ready")
        ttk.Label(progress_frame, textvariable=self.progress_var).grid(row=0, column=0, sticky=tk.W)
        
        self.progress_bar = ttk.Progressbar(
            progress_frame,
            mode='indeterminate',
            length=400
        )
        self.progress_bar.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=5)
        progress_frame.columnconfigure(0, weight=1)
        
        # Log output
        log_frame = ttk.LabelFrame(main_frame, text="Log Output", padding="10")
        log_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=10, width=70)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=6, column=0, columnspan=3, pady=10)
        
        self.process_button = ttk.Button(
            button_frame,
            text="Start Processing",
            command=self.start_processing,
            width=20
        )
        self.process_button.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            button_frame,
            text="Clear Log",
            command=self.clear_log,
            width=20
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            button_frame,
            text="Open Output Folder",
            command=self.open_output_folder,
            width=20
        ).pack(side=tk.LEFT, padx=5)
        
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(5, weight=1)
    
    def browse_video(self):
        """Browse for video file"""
        filename = filedialog.askopenfilename(
            title="Select Video File",
            filetypes=[
                ("Video files", "*.mp4 *.avi *.mov *.mkv *.flv *.wmv"),
                ("All files", "*.*")
            ]
        )
        if filename:
            self.video_path_var.set(filename)
            self.video_path = filename
            self.log(f"Selected video: {filename}")
    
    def browse_output(self):
        """Browse for output directory"""
        directory = filedialog.askdirectory(title="Select Output Directory")
        if directory:
            self.output_path_var.set(directory)
            self.output_dir = directory
            self.log(f"Output directory: {directory}")
    
    def log(self, message):
        """Add message to log text widget"""
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.root.update_idletasks()
    
    def clear_log(self):
        """Clear log text widget"""
        self.log_text.delete(1.0, tk.END)
    
    def open_output_folder(self):
        """Open output folder in file explorer"""
        output_dir = self.output_path_var.get() or config.OUTPUT_DIR
        if os.path.exists(output_dir):
            if sys.platform == "win32":
                os.startfile(output_dir)
            elif sys.platform == "darwin":
                os.system(f"open {output_dir}")
            else:
                os.system(f"xdg-open {output_dir}")
        else:
            messagebox.showwarning("Warning", "Output directory does not exist yet.")
    
    def start_processing(self):
        """Start video processing in separate thread"""
        if self.processing:
            messagebox.showwarning("Warning", "Processing is already in progress.")
            return
        
        video_path = self.video_path_var.get()
        if not video_path:
            messagebox.showerror("Error", "Please select a video file.")
            return
        
        # Validate video
        is_valid, message = validate_video(video_path)
        if not is_valid:
            messagebox.showerror("Error", f"Invalid video file:\n{message}")
            return
        
        output_dir = self.output_path_var.get() or config.OUTPUT_DIR
        
        # Get settings
        confidence = self.confidence_var.get()
        frame_skip = self.frame_skip_var.get()
        save_frames = self.save_frames_var.get()
        upload_enabled = self.upload_var.get()
        
        # Update UI
        self.processing = True
        self.process_button.config(state='disabled')
        self.progress_var.set("Processing...")
        self.progress_bar.start()
        self.log("=" * 60)
        self.log("Starting video processing...")
        self.log(f"Video: {video_path}")
        self.log(f"Output: {output_dir}")
        self.log(f"Confidence: {confidence}")
        self.log(f"Frame Skip: {frame_skip}")
        self.log("=" * 60)
        
        # Start processing in thread
        thread = threading.Thread(
            target=self.process_video_thread,
            args=(video_path, output_dir, confidence, save_frames, frame_skip, upload_enabled),
            daemon=True
        )
        thread.start()
    
    def process_video_thread(self, video_path, output_dir, confidence, save_frames, frame_skip, upload_enabled):
        """Process video in separate thread"""
        try:
            # Redirect logging to GUI
            class GUILogHandler(logging.Handler):
                def __init__(self, text_widget):
                    super().__init__()
                    self.text_widget = text_widget
                
                def emit(self, record):
                    msg = self.format(record)
                    self.text_widget.insert(tk.END, msg + "\n")
                    self.text_widget.see(tk.END)
            
            # Add GUI handler to logger
            gui_handler = GUILogHandler(self.log_text)
            gui_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
            if logger:
                logger.addHandler(gui_handler)
            
            # Process video
            success = process_video(
                video_path=video_path,
                output_dir=output_dir,
                confidence=confidence,
                save_frames=save_frames,
                frame_skip=frame_skip,
                upload_enabled=upload_enabled
            )
            
            # Update UI
            self.root.after(0, self.processing_complete, success)
            
        except Exception as e:
            self.root.after(0, self.processing_error, str(e))
    
    def processing_complete(self, success):
        """Called when processing completes"""
        self.processing = False
        self.process_button.config(state='normal')
        self.progress_bar.stop()
        
        if success:
            self.progress_var.set("Processing Complete!")
            self.log("=" * 60)
            self.log("Processing completed successfully!")
            self.log("=" * 60)
            messagebox.showinfo("Success", "Video processing completed successfully!")
        else:
            self.progress_var.set("Processing Failed")
            self.log("=" * 60)
            self.log("Processing failed. Check log for details.")
            self.log("=" * 60)
            messagebox.showerror("Error", "Processing failed. Check log for details.")
    
    def processing_error(self, error_msg):
        """Called when processing encounters an error"""
        self.processing = False
        self.process_button.config(state='normal')
        self.progress_bar.stop()
        self.progress_var.set("Error")
        self.log(f"Error: {error_msg}")
        messagebox.showerror("Error", f"An error occurred:\n{error_msg}")


def main():
    """Launch GUI application"""
    root = tk.Tk()
    app = VideoAnalyzerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()

