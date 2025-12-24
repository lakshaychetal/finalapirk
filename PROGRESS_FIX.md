# Progress Tracking Fix

## Problem
The website was getting stuck at 15% progress even though the Swift photogrammetry process was running successfully and generating 3D models in the output folder.

## Root Cause
1. **Stdout Buffering**: Swift's `print()` statements were being buffered by the system, preventing Python from reading progress updates in real-time
2. **No Progress Visibility**: Even though STAGE: and SUCCESS: messages were being output by Swift, they weren't appearing in Python's subprocess output due to buffering
3. **No Fallback Mechanism**: The code relied entirely on parsing Swift's stdout for progress, with no alternative method

## Solution Implemented

### 1. Unbuffered Output
- Added `bufsize=0` to subprocess.Popen for unbuffered reading
- Set `NSUnbufferedIO=YES` environment variable for Swift process
- Added `flush=True` to all Python print statements

### 2. Output Folder Monitoring
Added a background thread that monitors the output folder while Swift is processing:
- Checks every 5 seconds for generated .usdz files
- Updates progress from 20% to 80% based on file detection
- Sends periodic heartbeat updates every 10 seconds
- Provides visual feedback even if stdout parsing fails

### 3. Better Logging
- All progress updates now include `flush=True`
- Added specific log messages for each type of update (progress, stage, success)
- Process return code is logged for debugging

## How It Works Now

1. **Upload (0-15%)**: Files uploaded and job queued
2. **Swift Launch (15%)**: Photogrammetry process starts
3. **Monitoring Phase (15-85%)**:
   - **Primary**: Parse Swift stdout for "Progress:", "STAGE:", "SUCCESS:" messages
   - **Fallback**: Monitor output folder for .usdz files every 5 seconds
   - **Heartbeat**: Send status updates every 10 seconds to show activity
4. **Finalization (85-100%)**: Verify files and mark as complete

## Testing

### To Test:
1. Open http://localhost:5001 in your browser
2. Upload new images (15+ images recommended)
3. Watch the progress bar update in real-time
4. Progress should now advance beyond 15% and show status messages
5. Download buttons should appear when complete

### Expected Behavior:
- Progress bar should update throughout processing
- Status messages should show stages like "Image Processing", "Photogrammetry", etc.
- Download buttons appear when 4 USDZ files are generated
- Total processing time: 1-3 minutes depending on image count

## Files Modified
- `/Users/mac/Desktop/finalapiradha/app.py`: Added output monitoring thread and improved subprocess handling
- `/Users/mac/Desktop/finalapiradha/photogrammetry_script.swift`: Added `fflush(stdout)` to ensure immediate output

## Next Steps (Optional Improvements)
1. **Progress File**: Have Swift write progress to a JSON file that Python can read
2. **WebSocket Heartbeat**: Send heartbeat messages to prevent client timeout
3. **Detailed Progress**: Show specific stages (mesh generation, texture optimization, etc.)
4. **Error Recovery**: Better error messages if Swift process fails
