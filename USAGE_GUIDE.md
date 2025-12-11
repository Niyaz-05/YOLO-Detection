# 📖 Complete Usage Guide

## Step-by-Step Instructions

### 🎯 Method 1: Using the GUI (Easiest - Recommended for Beginners)

#### Step 1: Install Dependencies
Open your terminal/command prompt and run:
```bash
pip install -r requirements.txt
```

**Note**: This will install:
- OpenCV for video processing
- PyTorch and YOLOv8 for object detection
- Other required libraries

#### Step 2: Launch the GUI
```bash
python gui.py
```

Or double-click:
- **Windows**: `run_gui.bat`
- **Linux/Mac**: `run_gui.sh` (make it executable first: `chmod +x run_gui.sh`)

#### Step 3: Use the GUI
1. **Select Video**: Click "Browse" next to "Video File" and choose your video
2. **Choose Output Folder**: (Optional) Click "Browse" next to "Output Directory" or leave default
3. **Adjust Settings** (Optional):
   - **Confidence Threshold**: Lower (0.2) = more detections, Higher (0.5) = fewer but more confident
   - **Frame Skip**: 1 = all frames (slower), 2+ = faster processing
   - **Save frames**: Check to save individual frames with bounding boxes
4. **Start Processing**: Click "Start Processing" button
5. **Wait**: Watch the progress bar and log output
6. **Done**: Click "Open Output Folder" to see results

---

### 🖥️ Method 2: Using Command Line (For Automation)

#### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

#### Step 2: Basic Usage
```bash
python main.py path/to/your/video.mp4
```

#### Step 3: Advanced Options

**Custom Output Directory:**
```bash
python main.py video.mp4 -o my_output_folder
```

**Adjust Confidence Threshold:**
```bash
python main.py video.mp4 -c 0.5
```
- Lower values (0.2) = detect more objects (may include false positives)
- Higher values (0.5) = only very confident detections

**Process Every 2nd Frame (Faster):**
```bash
python main.py video.mp4 --frame-skip 2
```

**Save Frames with Detections:**
```bash
python main.py video.mp4 -s
```

**Use Larger Model (Better Accuracy, Slower):**
```bash
python main.py video.mp4 --model yolov8m.pt
```

**Combine Multiple Options:**
```bash
python main.py video.mp4 -o results -c 0.4 --frame-skip 2 -s
```

---

## 📋 Real-World Examples

### Example 1: Basic Video Processing
```bash
# Process a video with default settings
python main.py my_video.mp4
```
**Result**: Creates `output/final_output.mp4` with only segments containing objects

### Example 2: Security Camera Footage
```bash
# Lower confidence to catch all people/cars
python main.py security_cam.mp4 -c 0.25 -o security_output
```
**Result**: Keeps all segments where people or vehicles are detected

### Example 3: Fast Processing of Long Video
```bash
# Process every 3rd frame for speed
python main.py long_video.mp4 --frame-skip 3 -o quick_output
```
**Result**: Faster processing, slightly less accurate but good for long videos

### Example 4: Detailed Analysis
```bash
# Save frames and use high confidence
python main.py analysis.mp4 -c 0.5 -s -o detailed_analysis
```
**Result**: 
- High confidence detections only
- Individual frames saved in `detailed_analysis/frames_with_objects/`
- CSV with all detection details

---

## 📁 Understanding the Output

After processing, you'll find in the output folder:

### 1. `final_output.mp4`
- The trimmed video containing ONLY segments with detected objects
- Original quality preserved
- All segments merged into one continuous video

### 2. `detections.csv`
Open in Excel or any spreadsheet app. Contains:
- **frame**: Frame number
- **timestamp**: Time in video (HH:MM:SS.mmm)
- **label**: Object type (person, car, etc.)
- **confidence**: Detection confidence (0.0-1.0)
- **x1, y1, x2, y2**: Bounding box coordinates

### 3. `frames_with_objects/` (if -s flag used)
- Individual frame images
- Bounding boxes drawn on detected objects
- Useful for verification

### 4. `processing.log`
- Detailed log of the entire process
- Useful for debugging

---

## ⚙️ Configuration Options

Edit `config.py` to change default settings:

```python
# Use GPU if available (change "cpu" to "cuda")
DEVICE = "cpu"

# Default confidence threshold
CONFIDENCE_THRESHOLD = 0.3

# Process every Nth frame (1 = all frames)
FRAME_SKIP = 1

# Minimum segment duration (seconds)
MIN_SEGMENT_DURATION = 0.5

# YOLO model (yolov8n.pt = nano, fastest)
# Options: yolov8n.pt, yolov8s.pt, yolov8m.pt, yolov8l.pt, yolov8x.pt
YOLO_MODEL = "yolov8n.pt"
```

---

## 🚀 Performance Tips

### For Speed:
- Use `--frame-skip 2` or higher
- Use smaller model: `yolov8n.pt` (default)
- Use CPU mode (no GPU setup needed)

### For Accuracy:
- Use `--frame-skip 1` (process all frames)
- Use larger model: `--model yolov8m.pt`
- Lower confidence: `-c 0.2`
- Enable GPU if available

### For Memory:
- Process shorter videos
- Use frame skipping
- Don't save frames unless needed

---

## ❓ Common Questions

### Q: How long does processing take?
**A**: Depends on video length and settings:
- 1-minute video: ~30 seconds to 2 minutes
- 10-minute video: ~5-15 minutes
- Use `--frame-skip 2` to speed up 2x

### Q: What objects can it detect?
**A**: YOLOv8 detects 80 classes including:
- People, cars, bikes, animals
- Laptops, phones, bags
- And many more (see YOLOv8 documentation)

### Q: First run is slow?
**A**: Yes, it downloads the YOLO model (~6MB) on first run. Subsequent runs are faster.

### Q: Can I use my own YOLO model?
**A**: Yes! Use `--model path/to/your/model.pt`

### Q: Video processing fails?
**A**: 
- Check if video file is valid
- Install FFmpeg for better compatibility
- Check `processing.log` for errors

### Q: No objects detected?
**A**: 
- Lower confidence: `-c 0.2`
- Check if video actually has detectable objects
- Try different YOLO model

---

## 🎬 Complete Workflow Example

Let's say you have a 30-minute security camera video and want to extract only parts with people:

```bash
# Step 1: Process with low confidence to catch all people
python main.py security_cam.mp4 -c 0.25 -o security_output

# Step 2: Check the output
# - Open output/security_output/final_output.mp4
# - Check detections.csv to see what was detected

# Step 3: If too many false positives, increase confidence
python main.py security_cam.mp4 -c 0.4 -o security_output_filtered
```

---

## 🔧 Troubleshooting

### Error: "Module not found"
**Solution**: Install dependencies
```bash
pip install -r requirements.txt
```

### Error: "FFmpeg not found"
**Solution**: 
- Install FFmpeg (see README.md)
- Or the app will use OpenCV (slower but works)

### Error: "CUDA out of memory"
**Solution**: 
- Use CPU: Edit `config.py`, set `DEVICE = "cpu"`
- Or use smaller model: `--model yolov8n.pt`
- Or increase frame skip: `--frame-skip 3`

### Error: "No objects detected"
**Solution**:
- Lower confidence: `-c 0.2`
- Check video actually has objects
- Try processing without frame skip: `--frame-skip 1`

---

## 📞 Need More Help?

1. Check `README.md` for detailed documentation
2. Check `processing.log` for error details
3. Review the code comments in each module

---

**Happy Processing! 🎥✨**

