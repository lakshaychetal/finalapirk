# 🎨 Visual Workflow Guide

## Complete User Journey

```
┌─────────────────────────────────────────────────────────────┐
│                     USER JOURNEY                             │
└─────────────────────────────────────────────────────────────┘

1️⃣ USER VISITS WEBSITE
   │
   ├─→ Opens: http://localhost:5000
   │   or http://YOUR_MAC_IP:5000
   │
   └─→ Sees beautiful upload interface
       🎨 Purple gradient background
       📤 Upload area with drag-and-drop
       📝 Instructions and requirements


2️⃣ USER UPLOADS IMAGES
   │
   ├─→ Drags 30 images into upload area
   │   or clicks "Select Images" button
   │
   ├─→ Sees preview of images
   │   🖼️ Thumbnail grid
   │   📊 File sizes
   │
   └─→ Clicks "Generate 3D Model" button
       ⏳ Upload starts...


3️⃣ UPLOAD TO SERVER
   │
   ├─→ Images sent to Flask server
   │   📤 Multipart form data
   │   📦 Saved to uploads/JOB_ID/
   │
   ├─→ Server creates unique job ID
   │   🆔 Example: "a1b2c3d4-e5f6-..."
   │
   └─→ User redirected to status page
       🔗 /status/JOB_ID


4️⃣ PROCESSING BEGINS
   │
   ├─→ Background worker picks up job
   │   🔄 From job queue
   │
   ├─→ WebSocket connection established
   │   🔌 Real-time updates
   │
   └─→ Swift script starts processing
       ⚙️  Photogrammetry pipeline


5️⃣ REAL-TIME PROGRESS
   │
   User sees live updates:
   │
   ├─→ [15%] Validating images...
   │   ✓ Found 30 images
   │   ✓ All images valid
   │
   ├─→ [30%] Starting 3D reconstruction...
   │   ⚙️  Processing feature points
   │
   ├─→ [60%] Progress: 60%
   │   🎨 Building mesh
   │
   ├─→ [80%] Generating textures...
   │   🖼️ Applying materials
   │
   └─→ [95%] Creating optimized variants...
       📦 4 models being generated


6️⃣ COMPLETION
   │
   ├─→ [100%] Complete! ✅
   │
   ├─→ Shows download buttons:
   │   📥 model_2MB.usdz (2.1 MB)
   │   📥 model_2.5MB.usdz (2.6 MB)
   │   📥 model_3MB.usdz (3.1 MB)
   │   📥 model_3.5MB.usdz (3.6 MB)
   │
   └─→ User downloads models 🎉


═══════════════════════════════════════════════════════════════
```

## Backend Processing Flow

```
┌─────────────────────────────────────────────────────────────┐
│                  BACKEND PROCESSING                          │
└─────────────────────────────────────────────────────────────┘

📤 UPLOAD RECEIVED
   │
   ├─→ Flask endpoint: /api/upload
   │   • Validates file types
   │   • Checks file sizes
   │   • Creates job folder
   │
   └─→ Saves to: uploads/JOB_ID/
       • img001.jpg
       • img002.jpg
       • ...


🔄 JOB QUEUE
   │
   ├─→ Job added to queue
   │   {
   │     "id": "job-uuid",
   │     "status": "queued",
   │     "progress": 0
   │   }
   │
   └─→ Background worker thread
       • Processes one job at a time
       • Prevents system overload


⚙️  SWIFT PROCESSING
   │
   ├─→ Execute: swift photogrammetry_script.swift
   │             <input_folder>
   │             <output_folder>
   │             <model_name>
   │
   ├─→ Image Processing
   │   • Find all image files
   │   • Filter by size/quality
   │   • Select best 32 images
   │   • Downscale to 3200px
   │   • Convert to JPEG 90%
   │   → Saved to temp folder
   │
   ├─→ Photogrammetry Session
   │   • RealityKit initialization
   │   • Feature detection
   │   • Point cloud generation
   │   • Mesh reconstruction
   │   • Texture mapping
   │   → Creates base_model.usdz
   │
   └─→ Optimization
       For each variant (2MB, 2.5MB, 3MB, 3.5MB):
       │
       ├─→ Extract USDZ
       │   • Unzip to temp folder
       │   • Access USD + textures
       │
       ├─→ Resize Textures
       │   • Convert PNG → JPEG
       │   • Resize to target resolution
       │   • Compress with quality setting
       │
       ├─→ Update USD References
       │   • Convert USDC → USDA
       │   • Replace .png → .jpg
       │   • Convert back to USDC
       │
       └─→ Repack USDZ
           • Package with usdzip
           • Verify file size
           → Saved to output/JOB_ID/


📦 OUTPUT
   │
   output/JOB_ID/
   │
   ├─→ model_2MB.usdz (2.1 MB)
   │   • 896px textures
   │   • 70% JPEG quality
   │
   ├─→ model_2.5MB.usdz (2.6 MB)
   │   • 1024px textures
   │   • 75% JPEG quality
   │
   ├─→ model_3MB.usdz (3.1 MB)
   │   • 1152px textures
   │   • 78% JPEG quality
   │
   └─→ model_3.5MB.usdz (3.6 MB)
       • 1280px textures
       • 82% JPEG quality


═══════════════════════════════════════════════════════════════
```

## Real-Time Communication

```
┌─────────────────────────────────────────────────────────────┐
│                 WEBSOCKET UPDATES                            │
└─────────────────────────────────────────────────────────────┘

CLIENT (Browser)          SERVER (Flask)          WORKER (Thread)
     │                         │                         │
     │─── connect() ──────────→│                         │
     │                         │                         │
     │←── connected ───────────│                         │
     │                         │                         │
     │─── join(job_id) ───────→│                         │
     │                         │                         │
     │                         │←─── update_job() ───────│
     │                         │    status: processing   │
     │                         │    progress: 15%        │
     │                         │                         │
     │←── job_update ──────────│                         │
     │    {progress: 15}       │                         │
     │                         │                         │
     │  [Updates UI]           │                         │
     │                         │                         │
     │                         │←─── update_job() ───────│
     │                         │    progress: 45%        │
     │                         │                         │
     │←── job_update ──────────│                         │
     │    {progress: 45}       │                         │
     │                         │                         │
     │  [Updates progress bar] │                         │
     │                         │                         │
     │                         │←─── update_job() ───────│
     │                         │    status: completed    │
     │                         │    progress: 100%       │
     │                         │                         │
     │←── job_update ──────────│                         │
     │    {status: completed}  │                         │
     │                         │                         │
     │  [Shows download links] │                         │
     │                         │                         │

═══════════════════════════════════════════════════════════════
```

## File System Layout

```
finalapiradha/
│
├── 📱 APPLICATION
│   ├── app.py                  ← Flask server (main entry point)
│   ├── config.py               ← Settings
│   └── photogrammetry_script.swift  ← Processing engine
│
├── 🌐 WEB INTERFACE
│   ├── templates/
│   │   ├── index.html          ← Upload page
│   │   └── status.html         ← Progress page
│   └── static/
│       ├── css/style.css       ← Styling
│       └── js/app.js           ← Client logic
│
├── 💾 DATA (auto-created)
│   ├── uploads/                ← Uploaded images
│   │   └── job-123/
│   │       ├── img1.jpg
│   │       ├── img2.jpg
│   │       └── ...
│   │
│   ├── processing/             ← Temp files (auto-cleanup)
│   │   └── temp_...
│   │
│   └── output/                 ← Generated models
│       └── job-123/
│           ├── model_2MB.usdz
│           ├── model_2.5MB.usdz
│           ├── model_3MB.usdz
│           └── model_3.5MB.usdz
│
└── 📚 DOCUMENTATION
    ├── README.md               ← Complete guide
    ├── QUICKSTART.md           ← 5-min setup
    ├── PROJECT_OVERVIEW.md     ← Architecture
    └── SETUP_COMPLETE.md       ← This file!

═══════════════════════════════════════════════════════════════
```

## Network Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    NETWORK ACCESS                            │
└─────────────────────────────────────────────────────────────┘

SCENARIO 1: Local Testing
┌─────────────┐
│   Browser   │
│  (Same Mac) │
└──────┬──────┘
       │ localhost:5000
       ↓
┌─────────────┐
│    Flask    │
│   Server    │
│  Port 5000  │
└─────────────┘


SCENARIO 2: Local Network
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Phone     │    │   Laptop    │    │   Tablet    │
└──────┬──────┘    └──────┬──────┘    └──────┬──────┘
       │                  │                  │
       │ 192.168.1.100:5000                 │
       └──────────────────┼──────────────────┘
                          │
                    WiFi Router
                          │
                          ↓
                   ┌─────────────┐
                   │   MacBook   │
                   │    (You)    │
                   │ 192.168.1.100
                   └─────────────┘


SCENARIO 3: Internet (via ngrok)
┌─────────────┐    ┌─────────────┐
│   Phone     │    │   Laptop    │
│  (Anywhere) │    │  (Anywhere) │
└──────┬──────┘    └──────┬──────┘
       │                  │
       │ https://abc123.ngrok.io
       └──────────────────┼───────── INTERNET ─────
                          │
                    ngrok Tunnel
                          │
                          ↓
                   ┌─────────────┐
                   │   MacBook   │
                   │ localhost:5000
                   └─────────────┘


═══════════════════════════════════════════════════════════════
```

## Technology Stack

```
┌─────────────────────────────────────────────────────────────┐
│                  TECHNOLOGY STACK                            │
└─────────────────────────────────────────────────────────────┘

Frontend
├─→ HTML5              (Structure)
├─→ CSS3               (Styling)
├─→ JavaScript         (Interactivity)
└─→ Socket.IO Client   (Real-time updates)

Backend
├─→ Python 3.9         (Server language)
├─→ Flask              (Web framework)
├─→ Flask-SocketIO     (WebSocket support)
└─→ Werkzeug           (File handling)

Processing
├─→ Swift              (Processing language)
├─→ RealityKit         (Photogrammetry)
├─→ USD Tools          (Model optimization)
└─→ SIPS               (Image processing)

Deployment
├─→ Eventlet           (Async server)
├─→ macOS 12+          (Operating system)
└─→ ngrok (optional)   (Internet tunneling)

═══════════════════════════════════════════════════════════════
```

---

## 🎯 Quick Reference

### Start Server
```bash
./start_server.sh
```

### Check Status
```bash
python3 verify_setup.py
```

### Test Upload
```bash
python3 example_client.py /path/to/images
```

### Find Your IP
```bash
ifconfig | grep "inet " | grep -v 127.0.0.1
```

### Install Packages
```bash
source venv/bin/activate
pip install -r requirements.txt
```

---

**Ready to launch? Run `./start_server.sh` and start creating! 🚀**
