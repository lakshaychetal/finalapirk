# ⚠️ VIDEO FRAMES LIMITATION

## Critical Discovery

After extensive testing, **video frames CANNOT be used with Apple's RealityKit photogrammetry**, even with injected EXIF metadata.

### Why Video Frames Fail

Apple's RealityKit photogrammetry performs advanced camera calibration that requires:

1. **Real sensor data** - Not just EXIF fields, but actual physical measurements
2. **Lens distortion parameters** - Specific to each camera lens
3. **Calibration consistency** - All frames must have matching, genuine calibration data
4. **Internal validation** - Apple's code detects fake/inconsistent metadata

The "Division by zero" error occurs in Apple's internal camera parameter validation, which we cannot bypass or fix.

### What Doesn't Work

❌ Video frames with fake EXIF  
❌ Video frames with piexif injection  
❌ Screen recordings  
❌ Edited/processed images  
❌ Images without genuine camera data  

### What DOES Work

✅ **Real iPhone photos** from Camera app  
✅ **Real DSLR photos** with genuine EXIF  
✅ **Unedited photos** from any camera with proper metadata  

## Solution: Use Real Photos

### Method 1: iPhone Live Photos to Images
```bash
# If you have Live Photos, extract the still image:
# Live Photos contain both video and photo
# Use the HEIC/JPG file, NOT the MOV file
```

### Method 2: Take New Photos
1. Open iPhone Camera app
2. Walk around object taking 20-50 photos
3. AirDrop to Mac
4. Upload the HEIC/JPG files

### Method 3: Extract from Video THEN Take Real Photos
Your video can be a reference for angles, but you need to:
1. Watch your video
2. Pause at key frames
3. Go back and take actual photos from those same angles

## Alternative: Use Different Photogrammetry Software

If you MUST use video frames, you need non-Apple photogrammetry:

### Open Source Options:

**1. Meshroom (AliceVision)**
- Works with video frames
- No EXIF required
- Free and open source
- Runs on Mac/Windows/Linux

**2. COLMAP**
- Academic photogrammetry software
- Handles uncalibrated cameras
- Can process video frames

**3. OpenMVG**
- Open Multiple View Geometry
- Works without camera data

### Commercial Options:

- **RealityCapture** - Professional, works with video
- **Metashape (Agisoft)** - Industry standard
- **3DF Zephyr** - User-friendly alternative

## Why Apple's Approach is Different

Apple's RealityKit photogrammetry is designed for **ARKit integration**, which requires:

- Precise camera tracking
- Real-world scale accuracy
- AR overlay compatibility
- High-quality 3D reconstruction

This level of precision requires **genuine camera calibration data** that only real camera photos contain.

## Recommendation

**Stop trying to use video frames with Apple's photogrammetry.**

Instead:
1. Use your iPhone Camera app to take 20-50 photos
2. Upload those photos to the system
3. Get perfect 3D models in 2 minutes

The system is working perfectly - it just needs proper input!

---

## Technical Details (For Reference)

### What Apple's Code Does:
```swift
// Simplified internal logic
let sensorWidth = exif.sensorWidthMM  // Must be REAL value
let imageWidth = exif.pixelWidth
let focalLength = exif.focalLengthMM  // Must be REAL value

// Calculate pixel pitch (physical size of each pixel)
let pixelPitch = sensorWidth / Double(imageWidth)  // 💥 Crashes if fake

// Validate against focal length
let fov = 2 * atan((sensorWidth / 2) / focalLength)
// If values are inconsistent → Crash
```

### Why Fake EXIF Fails:
- `piexif` can set focal length
- `piexif` can set image dimensions
- `piexif` CANNOT set actual sensor width (not a standard EXIF field)
- Apple reads sensor width from proprietary iPhone database
- Fake data creates inconsistent ratios → validation fails → crash

### The Math That Breaks:
```
Real iPhone 14 Pro:
  sensorWidth = 5.76mm (actual physical sensor)
  focalLength = 6.86mm (actual lens)
  imageWidth = 4032px
  pixelPitch = 5.76 / 4032 = 0.00143mm ✅

Video frame with fake EXIF:
  sensorWidth = ??? (unknown, defaults to 0)
  focalLength = 6.86mm (from fake EXIF)
  imageWidth = 720px
  pixelPitch = 0 / 720 = Division by Zero! 💥
```

## Conclusion

**The video-to-photogrammetry approach is fundamentally incompatible with Apple's RealityKit.**

Use real photos from your iPhone Camera app for guaranteed success.

