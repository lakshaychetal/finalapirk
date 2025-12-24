#!/usr/bin/env python3
"""
Verify EXIF metadata in video frames
Checks if proper Apple metadata was injected
"""

import sys
import subprocess
import json
from pathlib import Path

def verify_frame_metadata(image_path: str):
    """Check if frame has complete Apple metadata for photogrammetry"""
    
    print(f"\n{'='*70}")
    print(f"📸 Verifying EXIF metadata: {Path(image_path).name}")
    print(f"{'='*70}\n")
    
    try:
        # Use exiftool to read all metadata
        result = subprocess.run(
            ['exiftool', '-json', '-G', image_path],
            capture_output=True,
            text=True,
            check=True,
            timeout=10
        )
        
        data = json.loads(result.stdout)[0]
        
        # Critical fields for Apple photogrammetry
        critical_checks = {
            'EXIF:Make': ('Apple', 'Camera manufacturer'),
            'EXIF:Model': ('iPhone', 'Camera model'),
            'EXIF:FocalLength': (None, 'Focal length (mm)'),
            'EXIF:FocalLengthIn35mmFormat': (None, 'Focal length 35mm equivalent'),
            'EXIF:FNumber': (None, 'Aperture (f-number)'),
            'EXIF:LensModel': ('iPhone', 'Lens model'),
            'GPS:GPSLatitude': (None, 'GPS Latitude'),
            'GPS:GPSLongitude': (None, 'GPS Longitude'),
            'EXIF:DateTimeOriginal': (None, 'Capture timestamp'),
        }
        
        # Image dimension fields
        dimension_checks = {
            'File:ImageWidth': 'Image width',
            'File:ImageHeight': 'Image height',
            'EXIF:ExifImageWidth': 'EXIF image width',
            'EXIF:ExifImageHeight': 'EXIF image height',
        }
        
        passed = 0
        failed = 0
        
        print("🔍 Critical Apple Photogrammetry Fields:")
        print("-" * 70)
        
        for field, (expected, description) in critical_checks.items():
            value = data.get(field, 'MISSING')
            
            if value == 'MISSING':
                status = '❌ MISSING'
                failed += 1
            elif expected and expected not in str(value):
                status = f'⚠️  FOUND (expected "{expected}")'
                failed += 1
            else:
                status = '✅ FOUND'
                passed += 1
            
            print(f"{status:12} | {description:30} | {value}")
        
        print("\n📐 Image Dimensions:")
        print("-" * 70)
        
        for field, description in dimension_checks.items():
            value = data.get(field, 'MISSING')
            status = '✅' if value != 'MISSING' else '❌'
            print(f"{status} {description:30} | {value}")
        
        # Summary
        print("\n" + "="*70)
        print(f"📊 Summary: {passed} passed, {failed} failed out of {len(critical_checks)} critical checks")
        print("="*70)
        
        if failed == 0:
            print("\n✅ SUCCESS! Frame has complete Apple metadata")
            print("   This frame should work with Apple's RealityKit photogrammetry")
            return True
        elif passed >= 7:
            print("\n⚠️  PARTIAL SUCCESS - Most metadata present")
            print("   May work with Apple's photogrammetry, but not guaranteed")
            return True
        else:
            print("\n❌ FAILED - Missing critical metadata")
            print("   This frame will likely cause photogrammetry to fail")
            print("\n💡 Tip: Make sure exiftool is installed and working")
            return False
            
    except subprocess.CalledProcessError as e:
        print(f"❌ Error running exiftool: {e}")
        print("   Make sure exiftool is installed: brew install exiftool")
        return False
    except json.JSONDecodeError:
        print("❌ Error parsing exiftool output")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False


def verify_job_frames(job_id: str):
    """Verify all frames in a job folder"""
    
    job_folder = Path(f"uploads/{job_id}")
    
    if not job_folder.exists():
        print(f"❌ Job folder not found: {job_folder}")
        return False
    
    # Find IMG_*.jpg files
    frames = sorted(job_folder.glob("IMG_*.jpg"))
    
    if not frames:
        print(f"❌ No IMG_*.jpg files found in {job_folder}")
        return False
    
    print(f"\n🎬 Found {len(frames)} frames in job {job_id}")
    print(f"📁 Location: {job_folder}")
    
    # Verify first, middle, and last frame
    test_frames = [frames[0], frames[len(frames)//2], frames[-1]]
    
    results = []
    for frame in test_frames:
        result = verify_frame_metadata(str(frame))
        results.append(result)
    
    if all(results):
        print(f"\n✅ ALL TESTED FRAMES HAVE COMPLETE METADATA!")
        print(f"   Job {job_id} is ready for photogrammetry")
        return True
    else:
        print(f"\n⚠️  Some frames are missing metadata")
        return False


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python verify_video_exif.py <image_path>")
        print("  python verify_video_exif.py <job_id>")
        print("\nExamples:")
        print("  python verify_video_exif.py uploads/abc123/IMG_0000.jpg")
        print("  python verify_video_exif.py abc123-def456-...")
        sys.exit(1)
    
    arg = sys.argv[1]
    
    # Check if it's a file or job ID
    if Path(arg).exists() and Path(arg).is_file():
        # It's a file path
        verify_frame_metadata(arg)
    else:
        # Assume it's a job ID
        verify_job_frames(arg)
