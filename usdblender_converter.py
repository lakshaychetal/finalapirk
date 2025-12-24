import bpy
import sys

# Clear scene
bpy.ops.wm.read_factory_settings(use_empty=True)

# Get input and output paths
argv = sys.argv
argv = argv[argv.index("--") + 1:]
input_path = argv[0]
output_path = argv[1]

# Import USDZ
bpy.ops.wm.usd_import(filepath=input_path)

# Export to GLB
bpy.ops.export_scene.gltf(
    filepath=output_path,
    export_format='GLB',     # ensures binary GLB
    export_texcoords=True,
    export_normals=True,
    export_materials='EXPORT',
    export_animations=True,
    export_yup=True,
    export_apply=True
)

print(f"✅ Converted: {input_path} → {output_path}")
