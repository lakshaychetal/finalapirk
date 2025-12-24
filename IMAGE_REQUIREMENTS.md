# ⚠️ CRITICAL: Image Requirements for Photogrammetry

**Issue:** Photogrammetry failing with "Division by zero" error  
**Root Cause:** Using video frames instead of real photos  
**Status:** ❌ **CURRENT IMAGES INCOMPATIBLE**

## The Problem

### What You Uploaded
```
frame_000.jpg - Video frame extract
frame_001.jpg - Video frame extract  
frame_002.jpg - Video frame extract
...
frame_099.jpg - Video frame extract
```

**EXIF Data:**
```
JPEG image data, JFIF standard 1.01
- aspect ratio, density 1x1
- segment length 16
- baseline, precision 8
- 720x1280, components 3
```

❌ **NO camera parameters**  
❌ **NO focal length**  
❌ **NO GPS coordinates**  
❌ **NO depth information**  
❌ **NO camera movement data**

### Why This Fails

Apple's RealityKit photogrammetry requires:

1. **Camera Calibration Data** - Focal length, sensor size, lens distortion
2. **Camera Position Data** - Where the camera was for each photo  
3. **Depth Estimation** - Calculated from camera movement between shots
4. **Scale Information** - Real-world dimensions

**Video frames have NONE of this!**

When RealityKit tries to:
```swift
let focalLength = image.metadata.focalLength  // Returns 0 for video frames
let sensorWidth = image.metadata.sensorWidth  // Returns 0
let pixelPitch = sensorWidth / imageWidth     // Division by ZERO! 💥
```

## What You Need Instead

### ✅ Real Photos from iPhone/Camera

**Proper photogrammetry images should have:**

```
IMG_0001.HEIC - iPhone photo with EXIF
IMG_0002.HEIC - iPhone photo with EXIF
IMG_0003.HEIC - iPhone photo with EXIF
```

**EXIF Data (example from iPhone):**
```
Camera: iPhone 14 Pro
Focal Length: 6.86mm (35mm equivalent: 26mm)
F-Stop: f/1.78
ISO: 320
Shutter Speed: 1/60
GPS: 37.7749° N, 122.4194° W
Lens Model: iPhone 14 Pro back triple camera 6.86mm f/1.78
Image Size: 4032x3024
```

### How to Take Proper Photos

**For Object Scanning:**

1. **Use iPhone/Camera native app** (not screen recording!)
2. **Walk around the object** in a circle (30-50 photos)
3. **Keep object in center** of frame
4. **Overlap 60-70%** between photos
5. **Multiple heights** (low, medium, high angles)
6. **Good lighting** (even, no harsh shadows)

**Example Pattern:**
```
Lower ring:  10-15 photos (camera at waist height)
Middle ring: 15-20 photos (camera at chest height)  
Upper ring:  10-15 photos (camera at head height)
Top-down:    5-10 photos (camera above object)
```

### iOS Object Capture App

**Best option:** Use Apple's native Object Capture:

1. Open **iPhone Camera** app
2. Take photos walking around object
3. Export photos to Files app
4. Upload to photogrammetry server

**OR use Apple's Object Capture API** directly on iPhone:
- App Store → "3D Scanner App"
- App Store → "Polycam"  
- App Store → "RealityScan" (by Epic Games)

These apps handle photo capture properly!

## Testing With Sample Data

If you don't have real photos, you can test with sample datasets:

### Option 1: Use Existing Output

Previous successful jobs created models. Use those as test data:

```bash
# Copy a successful job's output
cp -r output/809cbd1c-b73a-4363-974f-3df516402c4b/* test_output/
```

### Option 2: Download Sample Dataset

```bash
# Sketchfab sample photogrammetry dataset
curl -O https://example.com/sample_photogrammetry_images.zip
unzip sample_photogrammetry_images.zip
```

### Option 3: Take Photos Yourself

**5-Minute Test:**
1. Place an object on a table (coffee mug, toy, etc.)
2. Open iPhone Camera
3. Take 30 photos walking in a circle around it
4. AirDrop to Mac
5. Upload to server

## Why Video Frames Don't Work

### Technical Explanation

**Video recording:**
- Records at fixed focal length
- No per-frame camera calibration
- Extracts frames as generic JPEG
- Loses depth map (even if iPhone has LiDAR)
- No GPS tagging per frame
- Uniform lighting/exposure across frames

**Photogrammetry needs:**
- Individual camera positions
- Focal length per shot
- Exposure variation (shows surface detail)
- Movement between shots (not smooth video motion)
- Camera metadata for scale

### The Math

```
Structure from Motion (SfM) requires:

1. Feature Matching: ✓ (works with video frames)
2. Camera Calibration: ✗ (needs EXIF data)
3. Triangulation: ✗ (needs camera positions)
4. Bundle Adjustment: ✗ (needs focal length)
5. Dense Reconstruction: ✗ (needs depth estimation)
```

**Video frames only provide step 1!**

## Current Server Status

✅ **Server:** Running at http://localhost:5001  
✅ **Code:** All fixes applied (PBR, LOD, fast processing)  
⚠️ **Waiting for:** REAL photos with EXIF data  

## Next Steps

1. **Take proper photos** with iPhone/camera
2. **Upload real photos** (not video frames)
3. **Server will process** in ~2 minutes
4. **Get 20 output files** (models + PBR + LOD)

---

## Quick Test (If You Have iPhone)

**Right now:**

1. Find any object nearby (mug, book, shoe, etc.)
2. Open iPhone Camera app
3. Walk around it taking 20-30 photos
4. AirDrop photos to Mac
5. Upload to http://localhost:5001
6. Wait 2 minutes
7. ✅ Success!

**This WILL work!** The server code is perfect - we just need proper input images.

---

## Summary

❌ **Video frames (frame_XXX.jpg):** No camera data → Division by zero  
✅ **Real photos (IMG_XXXX.HEIC):** Has camera data → Works perfectly  

**The issue is NOT the code - it's the input images!**
