# Quick Start Guide

## 🚀 Getting Started in 3 Steps

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Choose Your Interface

#### Option A: GUI (Easiest)
```bash
python gui.py
```

#### Option B: Command Line
```bash
python main.py your_video.mp4
```

### Step 3: Wait for Processing

The application will:
1. ✅ Load and validate your video
2. ✅ Detect objects using YOLO
3. ✅ Trim video to keep only segments with objects
4. ✅ Save output to `output/` folder

## 📁 Output Files

After processing, check the `output/` folder for:
- `final_output.mp4` - Your trimmed video
- `detections.csv` - All detections with timestamps
- `processing.log` - Detailed processing log

## 💡 Tips

- **First run**: The YOLO model will download automatically (~6MB)
- **Faster processing**: Use `--frame-skip 2` to process every 2nd frame
- **Better accuracy**: Lower confidence with `-c 0.2` to catch more objects
- **Save frames**: Use `-s` flag to save individual frames with detections

## 🎯 Example Commands

```bash
# Basic usage
python main.py video.mp4

# Custom settings
python main.py video.mp4 -o my_output -c 0.5 --frame-skip 2

# Save detection frames
python main.py video.mp4 -s
```

## ❓ Need Help?

Check `README.md` for detailed documentation and troubleshooting.

