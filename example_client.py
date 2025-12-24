#!/usr/bin/env python3
"""
Example client for the Photogrammetry API
Demonstrates how to programmatically upload images and track progress
"""

import requests
import time
import json
from pathlib import Path
import sys

# Server configuration
SERVER_URL = "http://localhost:5000"

def upload_images(image_folder):
    """
    Upload all images from a folder
    
    Args:
        image_folder: Path to folder containing images
        
    Returns:
        job_id if successful, None otherwise
    """
    folder = Path(image_folder)
    
    if not folder.exists():
        print(f"Error: Folder {image_folder} does not exist")
        return None
    
    # Get all image files
    image_extensions = {'.jpg', '.jpeg', '.png', '.heic', '.heif', '.tif', '.tiff'}
    image_files = [f for f in folder.iterdir() if f.suffix.lower() in image_extensions]
    
    if len(image_files) == 0:
        print(f"Error: No images found in {image_folder}")
        return None
    
    print(f"📸 Found {len(image_files)} images")
    print(f"📤 Uploading to {SERVER_URL}...")
    
    # Prepare files for upload
    files = []
    for img_file in image_files:
        files.append(('files[]', (img_file.name, open(img_file, 'rb'), 'image/jpeg')))
    
    try:
        response = requests.post(f"{SERVER_URL}/api/upload", files=files)
        
        # Close all file handles
        for _, file_tuple in files:
            file_tuple[1].close()
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                job_id = data['job_id']
                print(f"✅ Upload successful!")
                print(f"📋 Job ID: {job_id}")
                return job_id
            else:
                print(f"❌ Upload failed: {data.get('error')}")
                return None
        else:
            print(f"❌ Server error: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def check_status(job_id):
    """
    Check the status of a job
    
    Args:
        job_id: The job ID to check
        
    Returns:
        dict with job information
    """
    try:
        response = requests.get(f"{SERVER_URL}/api/job/{job_id}")
        if response.status_code == 200:
            return response.json()
        else:
            return None
    except Exception as e:
        print(f"Error checking status: {e}")
        return None

def wait_for_completion(job_id, poll_interval=5):
    """
    Wait for a job to complete, showing progress updates
    
    Args:
        job_id: The job ID to track
        poll_interval: Seconds between status checks
    """
    print(f"\n⏳ Tracking job {job_id}...")
    print("=" * 60)
    
    last_message = ""
    
    while True:
        status = check_status(job_id)
        
        if status is None:
            print("❌ Error: Could not fetch job status")
            break
        
        job_status = status.get('status')
        progress = status.get('progress', 0)
        message = status.get('message', '')
        
        # Only print if message changed
        if message != last_message:
            print(f"[{progress:3d}%] {message}")
            last_message = message
        
        if job_status == 'completed':
            print("=" * 60)
            print("✅ COMPLETE!")
            print(f"📦 Generated {len(status.get('output_files', []))} models:")
            for filename in status.get('output_files', []):
                print(f"   • {filename}")
            return True
            
        elif job_status == 'failed':
            print("=" * 60)
            print(f"❌ FAILED: {status.get('error', 'Unknown error')}")
            return False
        
        time.sleep(poll_interval)

def download_results(job_id, output_folder="."):
    """
    Download all generated models
    
    Args:
        job_id: The job ID
        output_folder: Where to save the files
    """
    status = check_status(job_id)
    
    if status is None or status.get('status') != 'completed':
        print("Job is not completed yet")
        return
    
    output_path = Path(output_folder)
    output_path.mkdir(parents=True, exist_ok=True)
    
    print(f"\n📥 Downloading results to {output_folder}...")
    
    for filename in status.get('output_files', []):
        try:
            url = f"{SERVER_URL}/api/download/{job_id}/{filename}"
            response = requests.get(url, stream=True)
            
            if response.status_code == 200:
                file_path = output_path / filename
                with open(file_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
                
                file_size_mb = file_path.stat().st_size / (1024 * 1024)
                print(f"   ✓ {filename} ({file_size_mb:.2f} MB)")
            else:
                print(f"   ✗ Failed to download {filename}")
                
        except Exception as e:
            print(f"   ✗ Error downloading {filename}: {e}")

def main():
    """Example usage"""
    
    if len(sys.argv) < 2:
        print("Usage:")
        print(f"  {sys.argv[0]} <image_folder> [output_folder]")
        print()
        print("Example:")
        print(f"  {sys.argv[0]} /path/to/images ./models")
        sys.exit(1)
    
    image_folder = sys.argv[1]
    output_folder = sys.argv[2] if len(sys.argv) > 2 else "./downloaded_models"
    
    print("🎯 Photogrammetry API Client")
    print("=" * 60)
    
    # Upload images
    job_id = upload_images(image_folder)
    
    if job_id is None:
        sys.exit(1)
    
    # Track progress
    success = wait_for_completion(job_id, poll_interval=3)
    
    if success:
        # Download results
        download_results(job_id, output_folder)
        print(f"\n🎉 Success! Models saved to: {output_folder}")
    else:
        print("\n❌ Processing failed")
        sys.exit(1)

if __name__ == '__main__':
    main()
