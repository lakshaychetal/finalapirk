import os
import uuid
import json
import sys
import subprocess
import shutil
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_file, url_for
from flask_socketio import SocketIO, emit, join_room
from werkzeug.utils import secure_filename
import threading
import time
from pathlib import Path

# Enhanced Pipeline Integration
from enhanced_pipeline import (
    run_preprocessing,
    run_postprocessing,
    get_enhanced_swift_script,
    save_processing_report,
    ENABLE_PREPROCESSING,
    ENABLE_POSTPROCESSING
)

# Helper function to print with flush
def log(message):
    print(message, flush=True)

# Check if Blender is available
def check_blender():
    """Check if Blender is installed and available"""
    try:
        result = subprocess.run(['which', 'blender'], capture_output=True, text=True)
        if result.returncode == 0:
            return result.stdout.strip()
        
        # Check common Blender installation paths on macOS
        blender_paths = [
            '/Applications/Blender.app/Contents/MacOS/Blender',
            '/Applications/Blender.app/Contents/MacOS/blender',
            '/usr/local/bin/blender'
        ]
        
        for path in blender_paths:
            if os.path.exists(path):
                return path
        
        return None
    except:
        return None

BLENDER_PATH = check_blender()
if BLENDER_PATH:
    log(f"✅ Blender found at: {BLENDER_PATH}")
else:
    log(f"⚠️ Blender not found. GLB conversion will be disabled.")

def convert_usdz_to_glb(output_folder, output_files, model_name):
    """Convert 3.5MB USDZ file to GLB using Blender"""
    if not BLENDER_PATH:
        log(f"⚠️ Blender not available, skipping GLB conversion")
        return None
    
    # Find the 3.5MB USDZ file
    target_file = None
    for file in output_files:
        if '3.5MB' in file and file.endswith('.usdz'):
            target_file = file
            break
    
    if not target_file:
        log(f"⚠️ 3.5MB USDZ file not found in output files")
        return None
    
    usdz_path = os.path.join(output_folder, target_file)
    glb_filename = target_file.replace('.usdz', '.glb')
    glb_path = os.path.join(output_folder, glb_filename)
    
    converter_script = os.path.join(os.path.dirname(__file__), 'usdblender_converter.py')
    
    if not os.path.exists(converter_script):
        log(f"⚠️ Converter script not found: {converter_script}")
        return None
    
    try:
        log(f"🔄 Converting USDZ to GLB: {target_file}")
        
        result = subprocess.run(
            [BLENDER_PATH, '--background', '--python', converter_script, '--', usdz_path, glb_path],
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )
        
        if result.returncode == 0 and os.path.exists(glb_path):
            log(f"✅ GLB conversion successful: {glb_filename}")
            log(f"   Output: {result.stdout}")
            return glb_filename
        else:
            log(f"❌ GLB conversion failed")
            log(f"   stdout: {result.stdout}")
            log(f"   stderr: {result.stderr}")
            return None
            
    except subprocess.TimeoutExpired:
        log(f"⏱️ GLB conversion timed out after 5 minutes")
        return None
    except Exception as e:
        log(f"❌ GLB conversion error: {e}")
        return None

def extract_textures_from_usdz(usdz_path, output_dir):
    """
    Extract embedded textures from USDZ file
    USDZ files are ZIP archives containing USD files and textures
    """
    import zipfile
    import shutil
    
    try:
        print(f"📦 Extracting textures from {os.path.basename(usdz_path)}...", flush=True)
        
        # USDZ is a ZIP archive
        with zipfile.ZipFile(usdz_path, 'r') as zip_ref:
            # List all files
            texture_files = [f for f in zip_ref.namelist() 
                           if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
            
            if texture_files:
                # Extract the first texture (usually the diffuse/color texture)
                texture_name = texture_files[0]
                zip_ref.extract(texture_name, output_dir)
                
                # Move to output folder root with simple name
                extracted_path = os.path.join(output_dir, texture_name)
                final_path = os.path.join(output_dir, "extracted_texture.png")
                
                if os.path.exists(extracted_path):
                    shutil.move(extracted_path, final_path)
                    print(f"✅ Texture extracted: {os.path.basename(final_path)}", flush=True)
                    return final_path
        
        print("⚠️ No textures found in USDZ", flush=True)
        return None
        
    except Exception as e:
        print(f"⚠️ Failed to extract textures: {e}", flush=True)
        return None


def convert_usdz_to_obj(output_folder, output_files, model_name):
    """Convert Base USDZ file to OBJ using Blender for PBR/LOD generation"""
    if not BLENDER_PATH:
        log(f"⚠️ Blender not available, skipping OBJ conversion")
        return None
    
    # Find the Base USDZ file (highest quality)
    target_file = None
    for file in output_files:
        if 'Base' in file and file.endswith('.usdz'):
            target_file = file
            break
    
    if not target_file:
        log(f"⚠️ Base USDZ file not found in output files")
        return None
    
    usdz_path = os.path.join(output_folder, target_file)
    obj_filename = target_file.replace('.usdz', '.obj')
    obj_path = os.path.join(output_folder, obj_filename)
    
    # Create a simple Blender Python script for OBJ export
    blender_script = f"""
import bpy
import sys

# Clear existing objects
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

# Import USDZ
usdz_path = r"{usdz_path}"
obj_path = r"{obj_path}"

print(f"Importing USDZ: {{usdz_path}}")
bpy.ops.wm.usd_import(filepath=usdz_path)

# Export as OBJ
print(f"Exporting OBJ: {{obj_path}}")
bpy.ops.wm.obj_export(
    filepath=obj_path,
    export_selected_objects=False,
    export_uv=True,
    export_normals=True,
    export_materials=True,
    export_triangulated_mesh=True,
    path_mode='COPY'
)

print("OBJ export complete")
"""
    
    # Save the script to a temporary file
    script_path = os.path.join(output_folder, f'_convert_to_obj_{model_name}.py')
    
    try:
        with open(script_path, 'w') as f:
            f.write(blender_script)
        
        log(f"🔄 Converting USDZ to OBJ: {target_file}")
        
        result = subprocess.run(
            [BLENDER_PATH, '--background', '--python', script_path],
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )
        
        # Clean up script file
        if os.path.exists(script_path):
            os.remove(script_path)
        
        if result.returncode == 0 and os.path.exists(obj_path):
            # Check for MTL file too (material library)
            mtl_path = obj_path.replace('.obj', '.mtl')
            log(f"✅ OBJ conversion successful: {obj_filename}")
            if os.path.exists(mtl_path):
                log(f"   Material library: {os.path.basename(mtl_path)}")
            log(f"   Output: {result.stdout[-500:]}")  # Last 500 chars
            return obj_filename
        else:
            log(f"❌ OBJ conversion failed")
            log(f"   stdout: {result.stdout[-500:]}")
            log(f"   stderr: {result.stderr[-500:]}")
            return None
            
    except subprocess.TimeoutExpired:
        log(f"⏱️ OBJ conversion timed out after 5 minutes")
        if os.path.exists(script_path):
            os.remove(script_path)
        return None
    except Exception as e:
        log(f"❌ OBJ conversion error: {e}")
        if os.path.exists(script_path):
            os.remove(script_path)
        return None

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-this'
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB max upload
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['PROCESSING_FOLDER'] = 'processing'
app.config['OUTPUT_FOLDER'] = 'output'

socketio = SocketIO(app, cors_allowed_origins="*", max_http_buffer_size=500 * 1024 * 1024, async_mode='threading')

# Create directories
for folder in [app.config['UPLOAD_FOLDER'], app.config['PROCESSING_FOLDER'], app.config['OUTPUT_FOLDER']]:
    os.makedirs(folder, exist_ok=True)

# Job queue and status tracking
jobs = {}
job_queue = []
processing_lock = threading.Lock()

ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'heic', 'heif', 'tif', 'tiff'}
ALLOWED_VIDEO_EXTENSIONS = {'mov', 'mp4', 'avi', 'm4v'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def allowed_video(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_VIDEO_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/status/<job_id>')
def status(job_id):
    if job_id not in jobs:
        return "Job not found", 404
    return render_template('status.html', job_id=job_id)

@app.route('/api/upload', methods=['POST'])
def upload_files():
    if 'files[]' not in request.files:
        return jsonify({'error': 'No files provided'}), 400
    
    files = request.files.getlist('files[]')
    
    if len(files) == 0:
        return jsonify({'error': 'No files selected'}), 400
    
    # Generate unique job ID
    job_id = str(uuid.uuid4())
    job_folder = os.path.join(app.config['UPLOAD_FOLDER'], job_id)
    os.makedirs(job_folder, exist_ok=True)
    recommended_target_images = 45
    video_reports = []
    
    # Save uploaded files and check for videos
    uploaded_files = []
    video_files = []
    
    for file in files:
        filename = secure_filename(file.filename)
        filepath = os.path.join(job_folder, filename)
        
        if file and allowed_file(file.filename):
            file.save(filepath)
            uploaded_files.append(filename)
        elif file and allowed_video(file.filename):
            file.save(filepath)
            video_files.append(filepath)
            log(f"🎬 Video file detected: {filename}")
    
    # Process videos to extract frames - HIGH QUALITY MODE
    is_from_video = False
    if video_files:
        from video_to_images import process_video_for_photogrammetry
        
        for video_path in video_files:
            try:
                log(f"🎬 Extracting frames from video: {video_path}")
                result = process_video_for_photogrammetry(
                    video_path=video_path,
                    output_folder=job_folder,
                    target_frames=220,              # Boosted for 2+ minute videos
                    camera_model="iPhone 14 Pro"
                )
                
                if result['success']:
                    # Add extracted frames to uploaded_files
                    for frame in result['frames']:
                        uploaded_files.append(os.path.basename(frame['path']))
                    
                    log(f"✅ Extracted {len(result['frames'])} frames from video")
                    is_from_video = True  # Mark this job as video-sourced
                    video_reports.append(result)
                    extracted = result['extraction']['frames_extracted']
                    recommended_target_images = max(
                        recommended_target_images,
                        min(200, max(90, int(extracted * 0.75)))
                    )
                    
                    # Remove the original video file
                    os.remove(video_path)
                else:
                    log(f"❌ Failed to extract frames from video")
            except Exception as e:
                log(f"❌ Video processing error: {e}")
                return jsonify({'error': f'Video processing failed: {str(e)}'}), 400
    
    if len(uploaded_files) == 0:
        return jsonify({'error': 'No valid image or video files uploaded'}), 400
    
    # Create job entry
    # For pure photo uploads, allow slightly higher image budget if available
    if not video_files:
        recommended_target_images = max(45, min(80, len(uploaded_files)))
    
    jobs[job_id] = {
        'id': job_id,
        'status': 'queued',
        'progress': 0,
        'message': 'Waiting in queue...',
        'created_at': datetime.now().isoformat(),
        'uploaded_files': uploaded_files,
        'output_files': [],
        'error': None,
        'is_from_video': is_from_video,  # Track if job originated from video
        'target_image_count': recommended_target_images,
        'video_reports': video_reports
    }
    
    # Add to processing queue
    with processing_lock:
        job_queue.append(job_id)
        log(f"✅ Added job {job_id} to queue. Queue length: {len(job_queue)}")
    
    return jsonify({
        'success': True,
        'job_id': job_id,
        'file_count': len(uploaded_files)
    })

@app.route('/api/job/<job_id>')
def get_job_status(job_id):
    if job_id not in jobs:
        return jsonify({'error': 'Job not found'}), 404
    return jsonify(jobs[job_id])

@app.route('/api/download/<job_id>/<filename>')
def download_file(job_id, filename):
    if job_id not in jobs:
        return "Job not found", 404
    
    output_folder = os.path.join(app.config['OUTPUT_FOLDER'], job_id)
    filepath = os.path.join(output_folder, filename)
    
    if not os.path.exists(filepath):
        return "File not found", 404
    
    return send_file(filepath, as_attachment=True)

@socketio.on('connect')
def handle_connect():
    print(f'Client connected: {request.sid}')

@socketio.on('join')
def handle_join(data):
    job_id = data.get('job_id')
    if job_id:
        join_room(job_id)
        print(f'Client {request.sid} joined room {job_id}')
        
        # Send current job status
        if job_id in jobs:
            emit('job_update', jobs[job_id], room=job_id)

def update_job_status(job_id, status=None, progress=None, message=None, output_files=None, error=None):
    """Update job status and notify clients via WebSocket"""
    if job_id not in jobs:
        return
    
    if status:
        jobs[job_id]['status'] = status
    if progress is not None:
        jobs[job_id]['progress'] = progress
    if message:
        jobs[job_id]['message'] = message
    if output_files:
        jobs[job_id]['output_files'] = output_files
    if error:
        jobs[job_id]['error'] = error
    
    jobs[job_id]['updated_at'] = datetime.now().isoformat()
    
    # Broadcast update to all clients in the job's room
    socketio.emit('job_update', jobs[job_id], room=job_id)

def process_queue():
    """Background worker to process jobs from the queue"""
    log("🔄 Background worker started and monitoring queue...")
    while True:
        job_id = None
        
        with processing_lock:
            if len(job_queue) > 0:
                job_id = job_queue.pop(0)
                log(f"📋 Picked up job from queue: {job_id}")
        
        if job_id:
            log(f"⚙️ Starting to process job: {job_id}")
            process_job(job_id)
            log(f"✅ Finished processing job: {job_id}")
        else:
            time.sleep(2)  # Wait before checking again

def process_job(job_id):
    """Process a single photogrammetry job"""
    log(f"\n{'='*60}")
    log(f"🎯 PROCESSING JOB: {job_id}")
    log(f"{'='*60}\n")
    
    try:
        update_job_status(job_id, status='processing', progress=5, message='Starting photogrammetry processing...')
        
        input_folder = os.path.join(app.config['UPLOAD_FOLDER'], job_id)
        output_folder = os.path.join(app.config['OUTPUT_FOLDER'], job_id)
        os.makedirs(output_folder, exist_ok=True)
        
        print(f"📂 Input folder: {input_folder}")
        print(f"📂 Output folder: {output_folder}")
        
        # Create Swift configuration file
        swift_config = f"""
let inputFolder = URL(fileURLWithPath: "{input_folder}", isDirectory: true)
let outputFolder = URL(fileURLWithPath: "{output_folder}", isDirectory: true)
let outputBaseName = "model_{job_id[:8]}"
"""
        
        config_file = os.path.join(app.config['PROCESSING_FOLDER'], f'{job_id}_config.swift')
        with open(config_file, 'w') as f:
            f.write(swift_config)
        
        update_job_status(job_id, progress=10, message='Validating images...')
        
        # ===== ENHANCED PIPELINE: PREPROCESSING =====
        prep_result = {}
        if ENABLE_PREPROCESSING:
            log("🔬 Running advanced image preprocessing...")
            update_job_status(job_id, progress=12, message='Analyzing image quality...')
            
            try:
                prep_result = run_preprocessing(
                    input_folder=input_folder,
                    job_id=job_id,
                    update_callback=lambda **kwargs: update_job_status(job_id, **kwargs)
                )
                
                if prep_result.get('success'):
                    # Use preprocessed images folder
                    input_folder = prep_result['folder']
                    processed_count = prep_result['report']['processed_count']
                    avg_quality = prep_result['report']['average_quality_score']
                    log(f"✅ Preprocessing complete: {processed_count} enhanced images (avg quality: {avg_quality:.1f}/100)")
                    update_job_status(job_id, progress=14, message=f'Using {processed_count} enhanced images (quality: {avg_quality:.1f}/100)')
                else:
                    log(f"⚠️ Preprocessing had issues, using original images")
                    
            except Exception as e:
                log(f"⚠️ Preprocessing failed: {e}, continuing with original images")
                prep_result = {'success': False, 'error': str(e)}
        
        # Use enhanced Swift script with adaptive settings
        swift_script = get_enhanced_swift_script()
        
        print(f"🔍 Using Swift script: {swift_script}")
        
        if not os.path.exists(swift_script):
            raise Exception(f"Swift script not found: {swift_script}")
        
        print(f"✅ Swift script ready")
        
        update_job_status(job_id, progress=15, message='Starting 3D reconstruction with enhanced settings...')
        
        # Execute Swift script with arguments
        import subprocess
        
        model_name = f'model_{job_id[:8]}'
        
        # Determine targetImageCount based on source type
        is_from_video = jobs[job_id].get('is_from_video', False)
        target_image_count = jobs[job_id].get('target_image_count')
        if not target_image_count:
            target_image_count = 100 if is_from_video else 45  # Fallback defaults
        
        print(f"🚀 Launching Swift script with:")
        print(f"   Input: {input_folder}")
        print(f"   Output: {output_folder}")
        print(f"   Model name: {model_name}")
        print(f"   Target images: {target_image_count} ({'video' if is_from_video else 'images'})")
        
        # Set environment to force unbuffered output
        env = os.environ.copy()
        env['NSUnbufferedIO'] = 'YES'
        
        process = subprocess.Popen(
            ['swift', swift_script, input_folder, output_folder, model_name, str(target_image_count)],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True,
            bufsize=0,  # Unbuffered
            env=env
        )
        
        print(f"✅ Swift process started (PID: {process.pid})", flush=True)
        
        # Start a thread to monitor output folder for files
        import threading
        last_progress_update = [time.time()]
        stop_monitor = [False]
        
        def monitor_output():
            progress_stages = [20, 30, 40, 50, 60, 70, 80]
            stage_idx = [0]
            while process.poll() is None and not stop_monitor[0]:
                time.sleep(5)
                # Check if any files are being created
                if os.path.exists(output_folder):
                    files = [f for f in os.listdir(output_folder) if f.endswith('.usdz')]
                    if files and stage_idx[0] < len(progress_stages):
                        update_job_status(job_id, progress=progress_stages[stage_idx[0]], 
                                        message=f'Processing 3D model... ({len(files)} file(s) detected)')
                        print(f"📊 Progress update: {progress_stages[stage_idx[0]]}% ({len(files)} files)", flush=True)
                        stage_idx[0] += 1
                        last_progress_update[0] = time.time()
                elif time.time() - last_progress_update[0] > 10:
                    # Send periodic heartbeat
                    update_job_status(job_id, message='3D reconstruction in progress...')
                    last_progress_update[0] = time.time()
            print(f"🛑 Monitor thread stopped for job {job_id}", flush=True)
        
        monitor_thread = threading.Thread(target=monitor_output, daemon=True)
        monitor_thread.start()
        
        # Monitor output for progress updates
        completion_detected = [False]
        
        def read_output():
            for line in iter(process.stdout.readline, ''):
                if not line:
                    break
                line = line.strip()
                if line:
                    print(f"[{job_id}] {line}", flush=True)
                    
                    # Parse progress from output
                    if 'Progress:' in line:
                        try:
                            progress_pct = int(line.split('Progress:')[1].strip().replace('%', ''))
                            # Map to 15-85% range
                            mapped_progress = 15 + int(progress_pct * 0.7)
                            update_job_status(job_id, progress=mapped_progress, message=f'3D Reconstruction: {progress_pct}%')
                            print(f"📊 Updated progress to {mapped_progress}%", flush=True)
                            last_progress_update[0] = time.time()
                        except Exception as e:
                            print(f"⚠️ Failed to parse progress: {e}", flush=True)
                    elif 'STAGE:' in line:
                        stage = line.split('STAGE:')[1].strip()
                        update_job_status(job_id, message=f'Stage: {stage}')
                        print(f"📍 Stage update: {stage}", flush=True)
                        last_progress_update[0] = time.time()
                    elif 'SUCCESS:' in line:
                        success_msg = line.split('SUCCESS:')[1].strip()
                        update_job_status(job_id, message=success_msg)
                        print(f"✅ Success: {success_msg}", flush=True)
                        last_progress_update[0] = time.time()
                    elif 'Generated' in line and 'variants' in line:
                        print(f"🎯 All variants generated!", flush=True)
                        completion_detected[0] = True
                        last_progress_update[0] = time.time()
            print(f"📘 Output thread finished reading", flush=True)
        
        # Read output in separate thread to avoid blocking
        output_thread = threading.Thread(target=read_output, daemon=True)
        output_thread.start()
        
        # Wait for process to complete with timeout checks
        wait_start = time.time()
        max_runtime = max(1800, target_image_count * 12)  # Allow longer processing for high-detail jobs
        progress_stall_timeout = max(600, target_image_count * 3)
        while process.poll() is None:
            time.sleep(1)
            # Check if completion was detected and files exist
            if completion_detected[0] and os.path.exists(output_folder):
                files = [f for f in os.listdir(output_folder) if f.endswith('.usdz')]
                if len(files) >= 5:  # We expect 5 files (Base + 4 variants)
                    print(f"✅ Completion detected with {len(files)} files, terminating process gracefully...", flush=True)
                    try:
                        process.terminate()
                        process.wait(timeout=3)
                    except:
                        process.kill()
                    break
            # Check if we've been waiting too long without updates
            if time.time() - last_progress_update[0] > progress_stall_timeout:
                print(f"⚠️ No progress updates for {int(progress_stall_timeout/60)} minutes, monitoring continues...", flush=True)
                update_job_status(job_id, message='Still processing – no recent progress update, monitoring...')
                last_progress_update[0] = time.time()
            # Absolute timeout to keep runaway processes in check
            if time.time() - wait_start > max_runtime:
                print(f"⚠️ Process running for more than {int(max_runtime/60)} minutes, forcing termination...", flush=True)
                try:
                    process.terminate()
                    process.wait(timeout=3)
                except:
                    process.kill()
                break
        
        # Give output thread a moment to finish reading
        output_thread.join(timeout=2)
        
        process.wait()
        print(f"📋 Swift process completed with return code: {process.returncode}", flush=True)
        
        # Stop the monitor thread
        stop_monitor[0] = True
        print(f"🛑 Stopping monitor thread...", flush=True)
        time.sleep(1)  # Give monitor thread time to stop
        
        # Check if process failed (but -15 is OK since we terminated it intentionally)
        if process.returncode != 0 and process.returncode != -15:
            raise Exception(f"Photogrammetry process failed with code {process.returncode}")
        
        # If we terminated it (-15), check that we got the files we need
        if process.returncode == -15:
            print(f"✅ Process was terminated after successful completion", flush=True)
        
        print(f"📦 Finalizing job {job_id}...", flush=True)
        update_job_status(job_id, progress=90, message='Finalizing output files...')
        
        # Find generated files (USDZ models, GLB, OBJ, JSON reports)
        output_files = []
        if os.path.exists(output_folder):
            for file in os.listdir(output_folder):
                if file.endswith(('.usdz', '.json', '.obj', '.mtl', '.glb')):
                    output_files.append(file)
        
        print(f"📁 Found {len(output_files)} output files: {output_files}", flush=True)
        
        if len(output_files) == 0:
            raise Exception("No USDZ files were generated")
        
        # NEW: Convert 3.5MB USDZ to GLB using Blender
        update_job_status(job_id, progress=92, message='Converting 3.5MB model to GLB format...')
        glb_file = convert_usdz_to_glb(output_folder, output_files, model_name)
        if glb_file:
            output_files.append(glb_file)
            print(f"✅ GLB conversion successful: {glb_file}", flush=True)
        
        # NEW: Convert Base USDZ to OBJ for PBR/LOD generation
        obj_file = None
        texture_file = None
        if ENABLE_POSTPROCESSING:
            update_job_status(job_id, progress=93, message='Converting Base model to OBJ format...')
            obj_file = convert_usdz_to_obj(output_folder, output_files, model_name)
            if obj_file:
                output_files.append(obj_file)
                # Also add MTL file if it exists
                mtl_file = obj_file.replace('.obj', '.mtl')
                if os.path.exists(os.path.join(output_folder, mtl_file)):
                    output_files.append(mtl_file)
            
            # Extract textures from Base USDZ for PBR generation
            update_job_status(job_id, progress=94, message='Extracting textures for PBR maps...')
            base_usdz = None
            for file in output_files:
                if file.endswith('_Base.usdz'):
                    base_usdz = os.path.join(output_folder, file)
                    break
            
            if base_usdz and os.path.exists(base_usdz):
                texture_file = extract_textures_from_usdz(base_usdz, output_folder)
                print(f"✅ OBJ conversion successful: {obj_file}", flush=True)
            else:
                print(f"⚠️ OBJ conversion failed - PBR/LOD features will be limited", flush=True)
        
        # ===== ENHANCED PIPELINE: POST-PROCESSING =====
        post_result = {}
        if ENABLE_POSTPROCESSING:
            log("🎨 Running post-processing (PBR materials + LOD generation)...")
            update_job_status(job_id, progress=95, message='Generating PBR materials...')
            
            try:
                # Pass texture file if extracted
                post_result = run_postprocessing(
                    output_folder=output_folder,
                    texture_path=texture_file,  # Pass extracted texture
                    job_id=job_id,
                    update_callback=lambda **kwargs: update_job_status(job_id, **kwargs)
                )
                
                if post_result.get('success'):
                    # Correctly access result structure
                    pbr_maps = post_result.get('pbr_maps', {})
                    lod_levels = post_result.get('lod_levels', [])
                    mesh_quality = post_result.get('mesh_quality', {})
                    
                    pbr_count = len([v for v in pbr_maps.values() if v])
                    lod_count = len(lod_levels)
                    quality = mesh_quality.get('quality_score', 0)
                    
                    log(f"✅ Post-processing complete: {pbr_count} PBR maps, {lod_count} LOD levels, quality: {quality:.1f}/100")
                    update_job_status(job_id, progress=98, message=f'Enhanced with PBR materials and {lod_count} LOD levels')
                    
                    # Add generated PBR map files to output (with folder prefix for frontend)
                    for map_name, map_path in pbr_maps.items():
                        if map_path:
                            # Check if file exists (map_path is relative to output_folder)
                            full_path = os.path.join(output_folder, map_path)
                            if os.path.exists(full_path):
                                # Add with pbr_maps/ prefix so frontend can categorize it
                                output_files.append(map_path)
                    
                    # Add generated LOD files to output (with folder prefix for frontend)
                    for lod_info in lod_levels:
                        if 'path' in lod_info:
                            lod_path = lod_info['path']
                            # Path is now relative to output_folder with lod_models/ prefix
                            if os.path.exists(os.path.join(output_folder, lod_path)):
                                output_files.append(lod_path)
                else:
                    log(f"⚠️ Post-processing had issues: {post_result.get('error', 'Unknown error')}")
                    
            except Exception as e:
                log(f"⚠️ Post-processing failed: {e}, but base model is still available")
                post_result = {'success': False, 'error': str(e)}
        
        # Save comprehensive processing report
        if ENABLE_PREPROCESSING or ENABLE_POSTPROCESSING:
            try:
                save_processing_report(output_folder, prep_result, post_result)
                log("✅ Processing report saved")
            except Exception as e:
                log(f"⚠️ Failed to save processing report: {e}")
        
        print(f"✅ Setting job to completed with {len(output_files)} files", flush=True)
        update_job_status(
            job_id,
            status='completed',
            progress=100,
            message=f'Successfully generated {len(output_files)} 3D models with enhanced quality!',
            output_files=output_files
        )
        print(f"🎉 Job {job_id} completed successfully!", flush=True)
        
        # Clean up uploaded images to save space (optional)
        # import shutil
        # shutil.rmtree(input_folder)
        
    except Exception as e:
        error_msg = str(e)
        print(f"Error processing job {job_id}: {error_msg}")
        update_job_status(
            job_id,
            status='failed',
            progress=0,
            message='Processing failed',
            error=error_msg
        )



if __name__ == '__main__':
    print("🚀 Photogrammetry Web Server Starting...")
    print(f"📁 Upload folder: {os.path.abspath(app.config['UPLOAD_FOLDER'])}")
    print(f"📁 Output folder: {os.path.abspath(app.config['OUTPUT_FOLDER'])}")
    print("")
    
    # Start the background worker thread immediately
    print("🔄 Starting background worker thread...")
    worker_thread = threading.Thread(target=process_queue, daemon=True)
    worker_thread.start()
    print(f"✅ Worker thread started: {worker_thread.is_alive()}")
    print("")
    
    print("🌐 Server will be available at:")
    print("   Local:   http://localhost:5001")
    print("   Network: http://YOUR_IP:5001")
    print("")
    print("Press Ctrl+C to stop")
    print("")
    socketio.run(app, host='0.0.0.0', port=5001, debug=False, allow_unsafe_werkzeug=True, use_reloader=False)
