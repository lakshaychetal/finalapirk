# 🎯 QUALITY SETTINGS - QUICK REFERENCE

## Current Configuration (HIGH QUALITY MODE)

### 📹 Video Frame Extraction
```
Frames:     150 (was 100)     ✨ +50% coverage
Quality:    98% (was 95%)     ✨ Better colors
Format:     JPEG with EXIF
Resolution: Original (no downscaling)
```

### 🔬 Photogrammetry Processing  
```
Detail:         HIGH (was Medium)      ✨ More polygons
Images Used:    80 (was 45)            ✨ Better accuracy
Input Size:     4096px (was 3200px)    ✨ Higher res textures
Input Quality:  95% (was 90%)          ✨ Color fidelity
Min Resolution: 720px (supports video frames)
```

### 📦 Output Variants (7 Models Generated)

#### Standard (AR Optimized)
```
2MB    →  896px textures,  70% quality
2.5MB  → 1024px textures,  75% quality
3MB    → 1152px textures,  78% quality
3.5MB  → 1280px textures,  82% quality
```

#### 🆕 High Quality (NEW!)
```
5MB_HQ   → 2048px textures, 90% quality  ⭐
7MB_UHQ  → 2560px textures, 92% quality  ⭐⭐
10MB_MAX → 4096px textures, 95% quality  ⭐⭐⭐
```

---

## 🎯 Best Practices

### Video Recording
- Resolution: **1080p or 4K**
- Duration: **30-120 seconds**
- Motion: **Slow circular movement**
- Lighting: **Bright, even, diffused**
- Coverage: **Complete 360°**

### Use Case → Variant
- iOS AR Quick Look → **2-3MB**
- Desktop Viewing → **5MB_HQ**
- Presentations → **7MB_UHQ**
- 3D Editing → **10MB_MAX**

---

## ⚡ Performance

### Processing Time (Approximate)
- 720p video:  5-15 minutes
- 1080p video: 10-25 minutes
- 4K video:    20-45 minutes

### Quality vs Speed
| Mode | Quality | Speed | Polygons | Texture |
|------|---------|-------|----------|---------|
| Reduced | ⭐ | 🚀🚀🚀 | Low | 512px |
| Medium | ⭐⭐ | 🚀🚀 | Medium | 1280px |
| **High** | ⭐⭐⭐ | 🚀 | **High** | **4096px** |
| Full | ⭐⭐⭐⭐ | 🐌 | Very High | 8192px |

**Current: HIGH mode** - Best balance of quality and speed

---

## 📊 Quality Impact

### More Frames (100 → 150)
- ✅ Better 360° coverage
- ✅ More viewing angles
- ✅ Smoother mesh reconstruction
- ⏱️ Slightly longer processing

### Higher Detail (Medium → High)
- ✅ More polygons (better geometry)
- ✅ Finer details captured
- ✅ Better edge definition
- ⏱️ 2-3x longer processing

### Better Textures (3200px → 4096px)
- ✅ Sharper texture details
- ✅ Better color accuracy
- ✅ Less blur on close-up
- 💾 Larger file sizes

---

## 🔧 Customization

Want to adjust settings? Edit these files:

### video_to_images.py (Line 73-76)
```python
target_frames: int = 150  # Change frame count
quality: int = 98         # Change JPEG quality (1-100)
```

### photogrammetry_script.swift (Line 653-658)
```swift
reconstructionDetail: .high  // .reduced, .medium, .high, .full
targetImageCount: 80         // Number of images to process
downscaleLongSide: 4096      // Max texture resolution
textureQualityInputJPEG: 95  // Input quality (1-100)
```

---

## 💡 Pro Tips

1. **Good lighting = Better results**
   - Use soft, diffused light
   - Avoid harsh shadows
   - Overcast days are perfect

2. **More frames = Better quality**
   - 150+ frames for complex objects
   - 100 frames for simple objects
   - 200+ frames for very detailed objects

3. **Video resolution matters**
   - 4K video → Excellent results
   - 1080p → Great results
   - 720p → Good results

4. **Slow movement is key**
   - Take 60+ seconds for full rotation
   - Steady, smooth motion
   - No sudden movements

5. **Choose right variant**
   - Web/AR: 2-5MB
   - Desktop: 5-7MB
   - Professional: 10MB

---

## ✅ Quick Test

To verify settings are applied:

```bash
# Check video extraction settings
grep -A 2 "target_frames" video_to_images.py

# Check photogrammetry settings  
grep -A 5 "let config = PhotogrammetryConfig" photogrammetry_script.swift

# Start server
python3 app.py
```

---

## 🎉 Result

You're now using **PROFESSIONAL-GRADE** settings optimized for:
- Maximum texture quality
- High polycount
- Best color accuracy
- Multiple quality variants

**Your 3D models will look significantly better!** 🚀✨
