# 🎬 Video to 3D Model Processing - Division by Zero Fix

## 🔍 Problem Identified

When processing videos to 3D models, the system was crashing with:
```
Swift/arm64e-apple-macos.swiftinterface:44238: Fatal error: Division by zero
Photogrammetry process failed with code -5
```

## 🎯 Root Cause

The issue occurred in `photogrammetry_script.swift` at the image filtering stage:

1. **Video frames extracted successfully** (100 frames at 720x1280 resolution)
2. **Swift script filtered out ALL images** because they didn't meet strict requirements:
   - Minimum resolution: `1800px` on the long side
   - Video frames: `1280px` (too small!)
3. **Division by zero occurred**:
   ```swift
   let count = min(config.targetImageCount, filtered.count)  // = 0
   let step = max(1, filtered.count / count)  // Division by ZERO!
   ```

## ✅ Solution Implemented

### 1. **Lowered Minimum Resolution Requirement**
Changed from `1800px` to `720px` to support standard video frames:
```swift
minLongSidePixels: 720,  // Lowered for video frame compatibility (was 1800)
```

### 2. **Added Fallback for Empty Filtered Images**
If all images are filtered out, the system now:
- Logs a warning with the filtering requirements
- Uses **all available images** without filtering
- Prevents division by zero

### 3. **Better Error Messages**
Added detailed logging to help debug image filtering issues:
```swift
if filtered.isEmpty {
    logger.logError("All images filtered out! Requirements:")
    logger.logError("  - Minimum resolution: \(config.minLongSidePixels)px on long side")
    logger.logError("  - File size: 50KB - \(Int(config.maxFileSizePerImage/1024))KB")
    logger.logError("Using all images without filtering...")
    // ... proceed with all images
}
```

### 4. **Safe Division**
Added guard clause to prevent division by zero:
```swift
guard count > 0 else {
    logger.logError("No valid images after filtering")
    throw NSError(...)
}

let step = max(1, filtered.count / count)  // Now safe!
```

## 📊 Video Processing Flow

```
Video Upload (e.g., 720x1280)
    ↓
Frame Extraction (video_to_images.py)
    ↓
100 frames with EXIF metadata
    ↓
Swift Photogrammetry Script
    ↓
Image Filtering (NOW: 720px min instead of 1800px)
    ↓
If all filtered out → Use all images
    ↓
Photogrammetry Processing
    ↓
3D Model Output (USDZ variants)
```

## 🎥 Video Requirements

### Supported Video Formats
- `.mov` (QuickTime)
- `.mp4` (MPEG-4)
- `.avi`
- `.mkv`

### Optimal Video Specifications
- **Resolution**: 720p or higher (720x1280, 1080x1920, etc.)
- **Frame Rate**: 30 FPS or higher
- **Duration**: 30-120 seconds
- **Motion**: Slow, steady circular motion around object
- **Lighting**: Consistent, well-lit environment
- **Object**: Single, well-defined object with good texture

### Frame Extraction Settings
- **Target Frames**: 100 frames (configurable)
- **Sampling**: Evenly distributed across video duration
- **Quality**: JPEG 95% quality
- **EXIF**: Full iPhone camera metadata injected

## 🛠️ Technical Details

### Video to Images Process (`video_to_images.py`)
1. Opens video with OpenCV
2. Calculates frame sampling interval
3. Extracts frames at regular intervals
4. Injects EXIF metadata using `exiftool`:
   - Camera model (iPhone 14 Pro)
   - Focal length and aperture
   - GPS coordinates (simulated circular path)
   - Sequential timestamps
   - Image dimensions

### Photogrammetry Process (`photogrammetry_script.swift`)
1. **Image Processing** (NOW FIXED):
   - Accepts 720px+ resolution (was 1800px)
   - Filters by file size (50KB - 5MB)
   - Falls back to all images if filtering fails
2. **Photogrammetry Session**:
   - RealityKit PhotogrammetrySession
   - Medium detail reconstruction
   - Sequential sample ordering
   - High feature sensitivity
3. **Model Optimization**:
   - Creates 4 variants (2.0, 2.5, 3.0, 3.5 MB)
   - Texture resolution optimization
   - JPEG quality adjustment

## 🚀 Usage

### Via Web Interface
1. Navigate to `http://localhost:5001`
2. Click "Choose File" and select video
3. Click "Upload & Process"
4. Wait for processing (2-30 minutes depending on video)
5. Download generated USDZ models

### Via Command Line
```bash
# Extract frames from video
python3 video_to_images.py input_video.mov ./frames 100

# Process extracted frames
swift photogrammetry_script.swift ./frames ./output model_name
```

## ✅ Verification

The fix ensures:
- ✅ No more division by zero errors
- ✅ Video frames (720p+) are accepted
- ✅ Graceful fallback if filtering is too strict
- ✅ Better error messages for debugging
- ✅ Successful 3D model generation from video

## 📝 Notes

- **Higher resolution videos** (1080p, 4K) produce better 3D models
- **Slower camera movement** = better reconstruction
- **Good lighting** is critical for feature detection
- **Video duration**: 30-120 seconds is optimal (too short = not enough angles, too long = processing time)
- **Frame count**: 100 frames is a good balance (more frames = longer processing)

## 🔧 Configuration

To adjust processing parameters, edit `photogrammetry_script.swift`:

```swift
let config = PhotogrammetryConfig(
    reconstructionDetail: .medium,      // .reduced, .medium, .full, .raw
    targetImageCount: 45,               // Number of images to process
    downscaleLongSide: 3200,           // Max resolution
    textureQualityInputJPEG: 90,       // JPEG quality (0-100)
    minLongSidePixels: 720,            // Min resolution requirement
    // ...
)
```

## 🎉 Result

The system now successfully processes videos to 3D models without crashes!
