# Photogrammetry Pipeline Improvements

## Changes Made (October 6, 2025)

### 1. Intelligent Image Selection (✅ ACTIVE)
**Location:** `ImageProcessor.selectAndProcessImages()`

Your script now automatically:
- ✅ **Selects best 45 images** from any number uploaded (was: uses all images)
- ✅ **Filters by quality:**
  - Minimum file size: 50KB
  - Maximum file size: 5MB
  - Minimum resolution: 1800px on long side
- ✅ **Even distribution:** Selects every Nth image to cover full range
  - 200 images uploaded → Selects every 4th image (200/45 ≈ 4)
  - 100 images uploaded → Selects every 2nd image
  - 40 images uploaded → Uses all 40 images

### 2. Image Preprocessing (✅ ACTIVE)
**Location:** `ImageProcessor.selectAndProcessImages()`

Before photogrammetry:
- ✅ Downscales to max 3200px (preserves detail while reducing noise)
- ✅ Converts all to JPEG at 90% quality (standardizes format)
- ✅ Renames sequentially (img_000.jpg, img_001.jpg, etc.)

### 3. Quality Settings (✅ ACTIVE)
**Location:** `PhotogrammetryProcessor.runPhotogrammetry()`

- ✅ `featureSensitivity: .high` (was .normal)
- ✅ `reconstructionDetail: .medium` (balanced quality/speed)
- ✅ `sampleOrdering: .sequential` (processes in order)

### 4. Texture Optimization (✅ ACTIVE)
**Location:** `AggressiveTextureOptimizer`

Generates 4 optimized variants:
- 2.0MB variant: 896px textures, 70% JPEG quality
- 2.5MB variant: 1024px textures, 75% JPEG quality
- 3.0MB variant: 1152px textures, 78% JPEG quality
- 3.5MB variant: 1280px textures, 82% JPEG quality

Plus 1 Base model (~28MB, full quality)

## Expected Results

### Before (Old System)
- ❌ Uses ALL uploaded images (too many = noise)
- ❌ No quality filtering (bad images = bad model)
- ❌ No preprocessing (inconsistent formats)
- ❌ Lower feature sensitivity

### After (Current System)
- ✅ Smart selection of 45 best images
- ✅ Quality filtering removes bad images
- ✅ Standardized preprocessing
- ✅ Higher feature sensitivity
- ✅ Better reconstruction quality

## Testing Instructions

1. **Upload 50-200 images** through the web interface
2. **System will automatically:**
   - Filter out low-quality images
   - Select 45 evenly-distributed images
   - Preprocess and optimize them
   - Generate 5 USDZ models (Base + 4 variants)

3. **Expected timeline:**
   - 50 images: ~60-90 seconds
   - 100 images: ~90-120 seconds (selects 45)
   - 200 images: ~90-120 seconds (selects 45)

## Configuration

To adjust settings, edit `photogrammetry_script.swift`:

```swift
let config = PhotogrammetryConfig(
    reconstructionDetail: .medium,      // .reduced, .medium, .high, .raw
    targetImageCount: 45,                // Number of images to select
    downscaleLongSide: 3200,            // Max resolution
    textureQualityInputJPEG: 90,        // JPEG quality (70-100)
    minLongSidePixels: 1800,            // Minimum image resolution
    ...
)
```

## Troubleshooting

### If models are still black/low quality:
1. Check uploaded images have good lighting
2. Ensure 360° coverage of object
3. Verify images overlap by 60-80%
4. Check terminal logs for "Processed X images" message

### If processing takes too long:
- Reduce `targetImageCount` from 45 to 32
- Change `reconstructionDetail` from `.medium` to `.reduced`

## Support

- Terminal shows progress in real-time
- Website updates every 5 seconds
- Check `/Users/mac/Desktop/finalapiradha/output/{job_id}/` for generated files
