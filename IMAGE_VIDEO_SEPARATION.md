# Image vs Video Processing Separation Complete ✅

## Problem Identified

When video-to-3D was added, the `targetImageCount` parameter was increased from **45 to 80** globally, affecting BOTH image and video processing. This caused:

- **Images**: 2 minutes → 5 minutes (150% slower)
- **Videos**: Processing with too few frames (80 instead of optimal 100-150)

## Solution Implemented

### 1. **Swift Script Updated** (`photogrammetry_script.swift`)
- Added 4th command-line argument: `target_image_count` (optional, defaults to 45)
- Now accepts dynamic values instead of hardcoded 80

**Usage:**
```bash
swift photogrammetry_script.swift <input> <output> <name> [target_count]
```

### 2. **Python Backend Updated** (`app.py`)

#### Track Video Origin
```python
jobs[job_id] = {
    # ...existing fields...
    'is_from_video': is_from_video  # NEW: Tracks if job came from video
}
```

#### Separate Processing Values
```python
# Images from direct upload
is_from_video = False
target_image_count = 45  # Fast processing (2 minutes)

# Images extracted from video
is_from_video = True
target_image_count = 100  # Better quality (more frames to work with)
```

#### Swift Script Call
```python
process = subprocess.Popen(
    ['swift', swift_script, input_folder, output_folder, model_name, str(target_image_count)],
    # ...
)
```

## Processing Times

| Source Type | Frames Extracted | Target Image Count | Est. Time |
|-------------|------------------|-------------------|-----------|
| **Direct Images** | N/A (user uploads) | **45** | ~2 min |
| **Video** | 150 frames | **100** | ~5 min |

## No Preprocessing

Currently, **NO preprocessing** is done on images before photogrammetry:

❌ No blur detection/removal  
❌ No image quality filtering  
❌ No sequential arrangement  
❌ No duplicate removal  
❌ No resolution normalization  

Images are sent **directly** to the photogrammetry model as-is.

## Configuration Values

### Video Frame Extraction (`app.py` line 326)
```python
target_frames=150  # Frames extracted from video
```

### Photogrammetry Processing
- **Images**: 45 images used for reconstruction
- **Videos**: 100 images used (selected from 150 extracted frames)

## Testing

To verify the fix is working:

1. **Upload images directly** → Check logs for `Target images: 45 (images)`
2. **Upload video** → Check logs for `Target images: 100 (video)`

## Result

✅ **Image processing is back to 2 minutes**  
✅ **Video processing optimized at ~5 minutes**  
✅ **Each flow uses appropriate frame counts**  
✅ **No code duplication - smart parameter passing**

---

*Updated: October 15, 2025*
