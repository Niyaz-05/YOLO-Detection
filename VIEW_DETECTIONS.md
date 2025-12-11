# How to View Object Detections with Bounding Boxes

To see object detections with bounding boxes like in the example image, follow these steps:

## 🎯 Method 1: Using GUI

1. **Launch the GUI:**
   ```bash
   python gui.py
   ```

2. **Select your video file**

3. **Enable "Save frames with detections" checkbox** ✅

4. **Click "Start Processing"**

5. **After processing**, check the `output/frames_with_objects/` folder
   - You'll find individual frame images with blue bounding boxes
   - Each detection shows: `label confidence_score` (e.g., "person 0.81")

## 🖥️ Method 2: Using Command Line

**Enable frame saving with the `-s` flag:**

```bash
python main.py your_video.mp4 -s
```

This will:
- ✅ Process the video
- ✅ Save frames with detections to `output/frames_with_objects/`
- ✅ Create the trimmed video
- ✅ Generate the CSV file

## 📁 Output Location

After processing, find your detection frames in:
```
output/
└── frames_with_objects/
    ├── frame_000001.jpg  (with bounding boxes)
    ├── frame_000002.jpg
    ├── frame_000003.jpg
    └── ...
```

## 🎨 What You'll See

Each saved frame will show:
- **Blue bounding boxes** around detected objects
- **Labels** showing object type (person, laptop, keyboard, chair, etc.)
- **Confidence scores** (0.00 to 1.00)
- **All detections** in that frame

Example labels you might see:
- `person 0.81`
- `laptop 0.39`
- `keyboard 0.31`
- `chair 0.48`

## 💡 Tips

- **Lower confidence** (`-c 0.2`) to see more detections
- **Higher confidence** (`-c 0.5`) for fewer, more accurate detections
- **Process all frames** (`--frame-skip 1`) for complete detection coverage

## 🔍 Viewing the Frames

You can:
1. Open the `frames_with_objects/` folder in Windows Explorer
2. View images in any image viewer
3. Use them for analysis or verification

---

**Note**: Frame saving is optional to save disk space. The CSV file always contains all detection data even without saving frames.

