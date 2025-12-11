# Smart Video Analyzer

**Automatic Object Detection, Trimming, and Memory Optimization**

A fully automated system that processes video files, detects objects using YOLO, and automatically removes sections where no objects are detected, creating an optimized output video with only relevant segments.

## 📋 Features

- ✅ **Video Input Module**: Supports multiple video formats (.mp4, .avi, .mov, .mkv, .flv, .wmv)
- ✅ **YOLO Detection Module**: Uses YOLOv8 for real-time object detection
- ✅ **Intelligent Video Trimming**: Automatically removes sections without detections
- ✅ **Segment Merging**: Combines all detected segments into a single output video
- ✅ **CSV Export**: Generates detailed detection logs with timestamps, labels, and confidence scores
- ✅ **GUI Interface**: User-friendly Tkinter-based graphical interface
- ✅ **CLI Support**: Command-line interface for automation
- ✅ **Optional Upload**: Support for local, FTP, or HTTP uploads

## 🚀 Installation

### Prerequisites

- Python 3.8 or higher
- FFmpeg (optional, but recommended for faster processing)

### Step 1: Install Python Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Install FFmpeg (Optional but Recommended)

**Windows:**
1. Download FFmpeg from https://ffmpeg.org/download.html
2. Extract and add to system PATH
3. Or use: `choco install ffmpeg` (if Chocolatey is installed)

**Linux:**
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

### Step 3: Download YOLO Model (Automatic)

The application will automatically download the YOLOv8 model on first run. Alternatively, you can manually download models from:
- [Ultralytics YOLOv8 Models](https://github.com/ultralytics/ultralytics)

## 📖 Usage

### GUI Mode (Recommended for Beginners)

Launch the graphical interface:

```bash
python gui.py
```

**GUI Features:**
- Drag and drop video file selection
- Real-time progress tracking
- Live log output
- Configurable detection settings
- One-click output folder access

### CLI Mode (For Automation)

Process a video from command line:

```bash
python main.py path/to/video.mp4
```

**CLI Options:**
```bash
python main.py video.mp4 [OPTIONS]

Options:
  -o, --output DIR       Output directory (default: output)
  -c, --confidence FLOAT Confidence threshold (default: 0.3)
  -s, --save-frames      Save frames with detections
  --frame-skip N         Process every Nth frame (default: 1)
  -u, --upload           Upload final video (if configured)
  --model PATH           YOLO model path (default: yolov8n.pt)
```

**Examples:**

```bash
# Basic usage
python main.py input.mp4

# Custom output directory and confidence
python main.py input.mp4 -o results -c 0.5

# Process every 2nd frame (faster processing)
python main.py input.mp4 --frame-skip 2

# Save detection frames
python main.py input.mp4 -s

# Use larger model for better accuracy
python main.py input.mp4 --model yolov8m.pt
```

## 📁 Project Structure

```
Smart Video Analyzer/
│
├── main.py              # Main CLI entry point
├── gui.py               # GUI application
├── detect.py            # YOLO detection module
├── trim_video.py        # Video trimming and merging
├── upload.py            # Upload functionality
├── utils.py             # Utility functions
├── config.py            # Configuration settings
├── requirements.txt     # Python dependencies
├── README.md            # This file
│
├── output/              # Output directory (created automatically)
│   ├── final_output.mp4
│   ├── detections.csv
│   └── frames_with_objects/  # (if enabled)
│
└── processing.log       # Processing logs
```

## ⚙️ Configuration

Edit `config.py` to customize:

- **YOLO Model**: Change `YOLO_MODEL` to use different models (yolov8n.pt, yolov8s.pt, yolov8m.pt, yolov8l.pt, yolov8x.pt)
- **Confidence Threshold**: Default detection confidence (0.0-1.0)
- **Device**: Use 'cpu' or 'cuda' for GPU acceleration
- **Frame Skip**: Process every Nth frame for faster processing
- **Min Segment Duration**: Minimum duration for segments (seconds)
- **Upload Settings**: Configure local, FTP, or HTTP uploads

## 📊 Output Files

### 1. `final_output.mp4`
The trimmed video containing only segments with detected objects.

### 2. `detections.csv`
CSV file with all detections containing:
- `frame`: Frame number
- `timestamp`: Timestamp (HH:MM:SS.mmm)
- `label`: Detected object class
- `confidence`: Detection confidence score
- `x1, y1, x2, y2`: Bounding box coordinates

### 3. `frames_with_objects/` (Optional)
Directory containing individual frames with bounding boxes drawn (if `-s` flag is used).

### 4. `processing.log`
Detailed processing log with timestamps and status messages.

## 🎯 How It Works

1. **Video Input**: Validates and loads the input video file
2. **Object Detection**: Runs YOLO detection on each frame (or every Nth frame)
3. **Segment Identification**: Groups continuous detections into segments
4. **Video Trimming**: Extracts only segments with detected objects
5. **Merging**: Combines all segments into a single output video
6. **Export**: Saves final video, CSV log, and optional frame images

## 🔧 Troubleshooting

### Issue: "FFmpeg not found"
**Solution**: Install FFmpeg or the application will fall back to OpenCV (slower).

### Issue: "CUDA out of memory"
**Solution**: 
- Use a smaller YOLO model (yolov8n.pt)
- Increase `FRAME_SKIP` in config.py
- Use CPU mode: Set `DEVICE = "cpu"` in config.py

### Issue: "No objects detected"
**Solution**:
- Lower the confidence threshold (`-c 0.2`)
- Check if the video actually contains detectable objects
- Try a different YOLO model

### Issue: "Model download fails"
**Solution**: 
- Check internet connection
- Manually download model from Ultralytics GitHub
- Place model file in project directory

## 📝 Example Workflow

1. **Input**: 10-minute video with objects only at:
   - 1:20 - 1:45
   - 4:00 - 4:12
   - 7:10 - 7:50

2. **Processing**: 
   - Detects objects in frames
   - Identifies 3 segments
   - Trims and extracts segments

3. **Output**: 
   - `final_output.mp4` (~2 minutes total)
   - `detections.csv` with all detection details
   - Memory optimized video file

## 🚀 Performance Tips

- **Faster Processing**: Use `--frame-skip 2` or higher
- **Better Accuracy**: Use larger models (yolov8m.pt, yolov8l.pt)
- **GPU Acceleration**: Install PyTorch with CUDA support
- **FFmpeg**: Use FFmpeg for faster video processing

## 📄 License

This project is provided as-is for educational and research purposes.

## 🤝 Contributing

Feel free to submit issues, fork the repository, and create pull requests.

## 📧 Support

For issues or questions, please check the troubleshooting section or open an issue on the repository.

---

**Built with**: Python, YOLOv8, OpenCV, FFmpeg, Tkinter

