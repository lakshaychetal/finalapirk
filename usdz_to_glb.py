#!/usr/bin/env python3
"""
USDZ to GLB Converter using Blender
Converts USDZ files to GLB format for web preview
"""

import bpy
import sys
import os

def convert_usdz_to_glb(usdz_path, glb_path):
    """Convert USDZ file to GLB using Blender"""
    
    print(f"🔄 Converting: {usdz_path} → {glb_path}")
    
    # Clear the scene
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    
    # Import USDZ
    print(f"📥 Importing USDZ...")
    bpy.ops.wm.usd_import(filepath=usdz_path)
    
    # Export as GLB
    print(f"📤 Exporting GLB...")
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format='GLB',
        export_texcoords=True,
        export_normals=True,
        export_materials='EXPORT',
        export_colors=True,
        use_selection=False,
        export_animations=False,
        export_apply=True
    )
    
    print(f"✅ Converted: {usdz_path} → {glb_path}")
    return True

if __name__ == "__main__":
    # Parse command line arguments
    # Expected: blender --background --python usdz_to_glb.py -- input.usdz output.glb
    
    argv = sys.argv
    argv = argv[argv.index("--") + 1:]  # Get arguments after --
    
    if len(argv) < 2:
        print("❌ Usage: blender --background --python usdz_to_glb.py -- input.usdz output.glb")
        sys.exit(1)
    
    usdz_file = argv[0]
    glb_file = argv[1]
    
    if not os.path.exists(usdz_file):
        print(f"❌ Error: USDZ file not found: {usdz_file}")
        sys.exit(1)
    
    try:
        convert_usdz_to_glb(usdz_file, glb_file)
        print(f"\n✅ Conversion successful!")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Conversion failed: {e}")
        sys.exit(1)
