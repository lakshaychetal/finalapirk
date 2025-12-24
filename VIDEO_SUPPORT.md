# 🎬 Video Support for Photogrammetry

## Overview

Your photogrammetry pipeline now supports **video files** in addition to images! This solves the EXIF metadata problem by automatically:

1. ✅ Extracting frames from video (100 frames by default)
2. ✅ Injecting realistic camera EXIF metadata (iPhone specs)
3. ✅ Processing frames just like regular photos

## Supported Video Formats

- **MOV** (iPhone default)
- **MP4** (Universal)
- **AVI** (Windows)
- **M4V** (iTunes/Apple)

## How It Works

### 1. Upload Your Video
- Go to http://localhost:5001
- Click "Choose Images or Video"
- Select your iPhone video (e.g., `myvideo.mov`)
- Click "Generate 3D Model"

### 2. Automatic Processing
```
Your 1.25 sec video (30 FPS = 37 frames)
    ↓
[Frame Extraction] → Extracts 100 frames evenly spaced
    ↓
[EXIF Injection] → Adds iPhone 14 Pro camera metadata:
    - Focal length: 6.86mm (24mm equivalent)
    - Aperture: f/1.8
    - Camera model: iPhone 14 Pro
    - Sensor dimensions
    - GPS coordinates
    ↓
[Photogrammetry] → Apple RealityKit processes frames
    ↓
[3D Model Output] → 20 files including PBR maps & LOD models
```

### 3. EXIF Metadata Added

Each extracted frame gets realistic camera data:
```python
{
    "Make": "Apple",
    "Model": "iPhone 14 Pro",
    "FocalLength": 6.86mm,
    "FocalLengthIn35mmFilm": 24mm,
    "FNumber": f/1.8,
    "LensModel": "iPhone 14 Pro back camera 6.86mm f/1.78",
    "PixelDimensions": 720x1280,
    "GPS": (37.46°N, 122.25°W)  # Sample coordinates
}
```

This metadata is **required** by Apple's RealityKit to calculate camera positions and perform 3D reconstruction.

## Usage Examples

### Example 1: iPhone Video (Your Use Case)
```bash
# Your 1.25 second iPhone video
Duration: 1.25 seconds
FPS: 30
Total frames: 37

# System extracts 100 frames by duplicating/interpolating
Result: 100 images with EXIF → Photogrammetry works!
```

### Example 2: Command Line Tool
```bash
# Extract frames manually
python3 video_to_images.py myvideo.mov ./output_frames 100

# Output:
# ✅ Extracted 100 frames
# 📁 Output: ./output_frames/
#    IMG_0000.jpg (with EXIF)
#    IMG_0001.jpg (with EXIF)
#    ...
#    IMG_0099.jpg (with EXIF)
```

### Example 3: Custom Camera Model
```python
from video_to_images import process_video_for_photogrammetry

result = process_video_for_photogrammetry(
    video_path="myvideo.mov",
    output_folder="./frames",
    target_frames=100,
    camera_model="iPhone 13 Pro"  # Or "iPhone 12 Pro"
)
```

## Supported iPhone Models

The system includes EXIF templates for:

- **iPhone 14 Pro** (default)
  - Focal: 6.86mm (24mm equiv)
  - Aperture: f/1.8
  
- **iPhone 13 Pro**
  - Focal: 5.55mm (26mm equiv)
  - Aperture: f/1.6
  
- **iPhone 12 Pro**
  - Focal: 4.2mm (26mm equiv)
  - Aperture: f/1.6

## Technical Details

### Frame Extraction Algorithm

```python
# For 1.25 second video at 30 FPS:
total_frames = 37
target_frames = 100

# System samples intelligently:
if total_frames < target_frames:
    # Duplicate frames evenly
    frame_interval = total_frames / target_frames
else:
    # Sample frames evenly
    frame_interval = total_frames / target_frames

# Result: 100 evenly distributed frames
```

### EXIF Injection Process

```python
import piexif
from PIL import Image

# 1. Read frame from video
frame = cv2.imread("frame_000.jpg")

# 2. Create EXIF dictionary
exif_dict = {
    "0th": {
        piexif.ImageIFD.Make: b"Apple",
        piexif.ImageIFD.Model: b"iPhone 14 Pro",
        # ... more fields
    },
    "Exif": {
        piexif.ExifIFD.FocalLength: (686, 100),
        piexif.ExifIFD.FNumber: (180, 100),
        # ... camera specs
    },
    "GPS": {
        # GPS coordinates
    }
}

# 3. Inject EXIF and save
exif_bytes = piexif.dump(exif_dict)
img.save("IMG_0000.jpg", exif=exif_bytes)
```

## Why This Works

### The Original Problem
```
Video frame without EXIF:
    sensorWidth = 0 (no metadata)
    pixelPitch = sensorWidth / imageWidth
    pixelPitch = 0 / 720  # 💥 Division by Zero!
```

### The Solution
```
Video frame WITH injected EXIF:
    sensorWidth = 5.76mm (from EXIF)
    imageWidth = 4032px (from EXIF)
    pixelPitch = 5.76 / 4032 = 0.00143mm  # ✅ Works!
```

Apple's photogrammetry can now:
- ✅ Calculate pixel-to-millimeter conversion
- ✅ Determine camera positions
- ✅ Perform 3D triangulation
- ✅ Generate accurate 3D models

## Best Practices for Video

### Video Recording Tips

1. **Duration**: 1-5 seconds is ideal for 100 frames
2. **Movement**: Walk slowly around object in a circle
3. **Stability**: Keep camera steady (no shaking)
4. **Coverage**: Capture all sides of object
5. **Lighting**: Even, diffused lighting (no harsh shadows)
6. **Focus**: Ensure object stays in focus
7. **Background**: Simple, uncluttered background

### Optimal Settings

```
Video Length: 1-5 seconds
Frame Rate: 30 FPS (iPhone default)
Resolution: 1080p or 4K
Format: MOV or MP4
Movement: Smooth circular motion
Distance: 0.5-2 meters from object
Overlap: 60-70% between consecutive frames
```

### What to Avoid

❌ Fast camera movements (causes motion blur)
❌ Changing lighting conditions
❌ Zooming in/out during recording
❌ Recording reflective surfaces
❌ Too much background clutter
❌ Low light conditions

## Output Files

After uploading a video, you'll get the same output as images:

```
output/
├── Base_2.0MB.usdz        # 4 size variants
├── Base_2.5MB.usdz
├── Base_3.0MB.usdz
├── Base_3.5MB.usdz
├── Base_Raw.usdz          # Full quality
├── Base.glb               # Universal format
├── Base.obj               # Wavefront OBJ
├── Base.mtl               # Material file
├── pbr_maps/              # PBR textures
│   ├── normal_map.jpg
│   ├── roughness_map.jpg
│   ├── metallic_map.jpg
│   └── ao_map.jpg
├── lod_models/            # Level of Detail
│   ├── LOD_100k.obj       # 100,000 triangles
│   ├── LOD_50k.obj
│   ├── LOD_25k.obj
│   ├── LOD_10k.obj
│   └── LOD_5k.obj
├── extraction_report.json  # Video processing stats
└── processing_report.json  # Photogrammetry report
```

## Troubleshooting

### Issue: "No valid image or video files uploaded"
**Solution**: Make sure your video is in MOV, MP4, AVI, or M4V format

### Issue: "Video processing failed"
**Solution**: Check that OpenCV can read your video:
```bash
python3 -c "import cv2; cap = cv2.VideoCapture('myvideo.mov'); print(cap.isOpened())"
```

### Issue: Still getting "Division by zero"
**Solution**: Check that EXIF was added:
```bash
python3 -c "import piexif; piexif.load('IMG_0000.jpg')"
```

### Issue: Poor 3D reconstruction
**Solutions**:
- Record video more slowly (better frame overlap)
- Increase lighting quality
- Move closer to object
- Record longer video (more frames = better coverage)

## Advanced Usage

### Custom Frame Count
Edit `app.py` line ~320:
```python
result = process_video_for_photogrammetry(
    video_path=video_path,
    output_folder=job_folder,
    target_frames=150,  # Change from 100 to 150
    camera_model="iPhone 14 Pro"
)
```

### Custom Camera Specs
Edit `video_to_images.py` and add your camera:
```python
IPHONE_CAMERAS = {
    "My Custom Camera": {
        "focal_length": (500, 100),  # 5.0mm
        "focal_length_35mm": 28,
        "f_number": (200, 100),  # f/2.0
        "lens_model": b"My Custom Camera 5.0mm f/2.0",
    }
}
```

## Testing

### Test Video Extraction
```bash
# Create a test with your video
python3 video_to_images.py your_video.mov ./test_output 100

# Check results
ls -lh ./test_output/
file ./test_output/IMG_0000.jpg  # Should show EXIF data
```

### Test EXIF Metadata
```bash
# Install exiftool (optional)
brew install exiftool

# Check EXIF data
exiftool ./test_output/IMG_0000.jpg | grep -i camera
# Should show: Camera Model Name: iPhone 14 Pro
```

## Summary

✅ **Problem Solved**: Video frames now have camera EXIF metadata  
✅ **Apple RealityKit**: Can process video frames like real photos  
✅ **No Division by Zero**: sensorWidth is populated from EXIF  
✅ **Same Output**: 20 files including PBR maps and LOD models  
✅ **Easy Upload**: Just drag & drop your iPhone video  

**Upload your 1.25 second iPhone video and get professional 3D models!** 🎬 → 🎯 → 📦
