#!/usr/bin/env python3
"""
Simple test to process an existing upload folder
"""
import sys
import subprocess
import os

if len(sys.argv) < 2:
    print("Usage: python3 test_process.py <upload_folder_name>")
    print("\nAvailable uploads:")
    for folder in os.listdir('uploads'):
        print(f"  - {folder}")
    sys.exit(1)

job_id = sys.argv[1]
input_folder = f"uploads/{job_id}"
output_folder = f"output/{job_id}"
model_name = f"model_{job_id[:8]}"

if not os.path.exists(input_folder):
    print(f"Error: Upload folder not found: {input_folder}")
    sys.exit(1)

os.makedirs(output_folder, exist_ok=True)

print(f"🎯 Processing job: {job_id}")
print(f"📂 Input: {input_folder}")
print(f"📂 Output: {output_folder}")
print(f"🏷️  Model name: {model_name}")
print("")

cmd = [
    'swift',
    'photogrammetry_script.swift',
    input_folder,
    output_folder,
    model_name
]

print(f"🚀 Running: {' '.join(cmd)}")
print("="*60)
print("")

result = subprocess.run(cmd)

print("")
print("="*60)
if result.returncode == 0:
    print("✅ Processing complete!")
    print(f"📦 Check output folder: {output_folder}")
else:
    print(f"❌ Processing failed with code {result.returncode}")

sys.exit(result.returncode)
