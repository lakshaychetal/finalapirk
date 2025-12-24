#!/usr/bin/env python3
"""
PBR Material Generator & Mesh Optimizer
Generates normal, roughness, metallic, and AO maps
"""

import cv2
import numpy as np
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PBRMaterialGenerator:
    """Generate PBR material maps from diffuse texture"""
    
    @staticmethod
    def generate_normal_map(height_map: np.ndarray, strength: float = 1.0) -> np.ndarray:
        """
        Sobel-based normal map generation
        """
        height_map = height_map.astype(np.float32) / 255.0
        
        # Calculate gradients
        grad_x = cv2.Sobel(height_map, cv2.CV_32F, 1, 0, ksize=3) * strength
        grad_y = cv2.Sobel(height_map, cv2.CV_32F, 0, 1, ksize=3) * strength
        
        # Create normal vectors
        normal = np.dstack((-grad_x, -grad_y, np.ones_like(height_map)))
        
        # Normalize
        norm = np.sqrt(np.sum(normal ** 2, axis=2, keepdims=True))
        normal = normal / (norm + 1e-8)
        
        # Convert to 0-255 RGB
        normal_map = ((normal + 1.0) * 0.5 * 255).astype(np.uint8)
        
        return normal_map
    
    @staticmethod
    def estimate_roughness(diffuse: np.ndarray) -> np.ndarray:
        """
        Estimate roughness from diffuse texture
        Darker areas = more rough, Lighter areas = more smooth
        """
        # Convert to grayscale
        gray = cv2.cvtColor(diffuse, cv2.COLOR_BGR2GRAY)
        
        # Calculate local variance (high variance = rough)
        kernel_size = 15
        local_mean = cv2.blur(gray.astype(np.float32), (kernel_size, kernel_size))
        local_sq_mean = cv2.blur((gray.astype(np.float32) ** 2), (kernel_size, kernel_size))
        variance = local_sq_mean - (local_mean ** 2)
        
        # Normalize variance to 0-255
        roughness = np.clip(variance / variance.max() * 255, 0, 255).astype(np.uint8)
        
        # Invert (high variance should be rough, which is brighter in roughness map)
        roughness = 255 - roughness
        
        return roughness
    
    @staticmethod
    def estimate_metallic(diffuse: np.ndarray) -> np.ndarray:
        """
        Estimate metallic map
        High saturation + high brightness = metallic
        """
        # Convert to HSV
        hsv = cv2.cvtColor(diffuse, cv2.COLOR_BGR2HSV)
        
        # Get saturation and value channels
        saturation = hsv[:, :, 1]
        value = hsv[:, :, 2]
        
        # Metallic areas have low saturation OR very high brightness
        metallic = np.where(
            (saturation < 50) & (value > 200),
            255,  # Likely metallic
            0     # Not metallic
        ).astype(np.uint8)
        
        # Smooth the result
        metallic = cv2.GaussianBlur(metallic, (15, 15), 0)
        
        return metallic
    
    @staticmethod
    def generate_ao_map(diffuse: np.ndarray) -> np.ndarray:
        """
        Fake ambient occlusion from diffuse texture
        Darker areas = more occluded
        """
        # Convert to grayscale
        gray = cv2.cvtColor(diffuse, cv2.COLOR_BGR2GRAY)
        
        # Apply bilateral filter to preserve edges while smoothing
        smoothed = cv2.bilateralFilter(gray, 9, 75, 75)
        
        # Darken dark areas more
        ao = np.power(smoothed / 255.0, 1.5) * 255
        ao = ao.astype(np.uint8)
        
        return ao
    
    @staticmethod
    def generate_pbr_maps(texture_path: str, output_dir: str) -> dict:
        """
        Generate all PBR maps from a single diffuse texture
        """
        texture_path = Path(texture_path)
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"🎨 Generating PBR maps for {texture_path.name}...")
        
        # Load diffuse texture
        diffuse = cv2.imread(str(texture_path))
        if diffuse is None:
            logger.error(f"❌ Failed to load texture: {texture_path}")
            return {}
        
        # Generate height map (grayscale of diffuse)
        gray = cv2.cvtColor(diffuse, cv2.COLOR_BGR2GRAY)
        
        # 1. Normal map
        logger.info("  📐 Generating normal map...")
        normal_map = PBRMaterialGenerator.generate_normal_map(gray, strength=2.0)
        normal_path = output_dir / f"{texture_path.stem}_normal.png"
        cv2.imwrite(str(normal_path), normal_map)
        
        # 2. Roughness map
        logger.info("  🎲 Generating roughness map...")
        roughness = PBRMaterialGenerator.estimate_roughness(diffuse)
        roughness_path = output_dir / f"{texture_path.stem}_roughness.jpg"
        cv2.imwrite(str(roughness_path), roughness, [cv2.IMWRITE_JPEG_QUALITY, 90])
        
        # 3. Metallic map
        logger.info("  ✨ Generating metallic map...")
        metallic = PBRMaterialGenerator.estimate_metallic(diffuse)
        metallic_path = output_dir / f"{texture_path.stem}_metallic.jpg"
        cv2.imwrite(str(metallic_path), metallic, [cv2.IMWRITE_JPEG_QUALITY, 90])
        
        # 4. Ambient occlusion map
        logger.info("  🌑 Generating AO map...")
        ao_map = PBRMaterialGenerator.generate_ao_map(diffuse)
        ao_path = output_dir / f"{texture_path.stem}_ao.jpg"
        cv2.imwrite(str(ao_path), ao_map, [cv2.IMWRITE_JPEG_QUALITY, 90])
        
        logger.info(f"✅ PBR maps generated successfully")
        
        # Return paths relative to the pbr_maps directory's parent
        # So if output_dir is "/path/to/output/pbr_maps", return "pbr_maps/filename.jpg"
        try:
            parent_dir = output_dir.parent
            return {
                'diffuse': str(texture_path),
                'normal': str(normal_path.relative_to(parent_dir)),
                'roughness': str(roughness_path.relative_to(parent_dir)),
                'metallic': str(metallic_path.relative_to(parent_dir)),
                'ao': str(ao_path.relative_to(parent_dir))
            }
        except ValueError:
            # If relative_to fails, return just the filename with pbr_maps/ prefix
            return {
                'diffuse': str(texture_path),
                'normal': f"pbr_maps/{normal_path.name}",
                'roughness': f"pbr_maps/{roughness_path.name}",
                'metallic': f"pbr_maps/{metallic_path.name}",
                'ao': f"pbr_maps/{ao_path.name}"
            }


class MeshOptimizer:
    """Mesh optimization utilities"""
    
    @staticmethod
    def validate_mesh_quality(obj_path: str) -> dict:
        """
        Analyze mesh quality metrics
        """
        try:
            import trimesh
        except ImportError:
            logger.warning("⚠️ trimesh not installed, skipping mesh validation")
            return {'error': 'trimesh not available'}
        
        logger.info(f"📊 Analyzing mesh quality: {Path(obj_path).name}")
        
        try:
            mesh = trimesh.load(obj_path)
            
            metrics = {
                'vertex_count': len(mesh.vertices),
                'face_count': len(mesh.faces),
                'watertight': bool(mesh.is_watertight),
                'volume': float(mesh.volume) if mesh.is_watertight else -1,
                'surface_area': float(mesh.area),
                'bounds': mesh.bounds.tolist(),
                'extents': mesh.extents.tolist()
            }
            
            # Calculate quality score
            issues = 0
            
            # Check for degenerate faces
            degenerate = np.where(mesh.area_faces < 1e-10)[0]
            if len(degenerate) > 0:
                issues += len(degenerate)
                metrics['degenerate_faces'] = len(degenerate)
            
            # Check topology
            metrics['is_watertight'] = mesh.is_watertight
            metrics['euler_number'] = mesh.euler_number
            
            # Overall quality score
            quality_score = max(0, 100 - (issues / len(mesh.faces) * 100))
            metrics['quality_score'] = round(quality_score, 2)
            
            logger.info(f"  ✓ Vertices: {metrics['vertex_count']:,}")
            logger.info(f"  ✓ Faces: {metrics['face_count']:,}")
            logger.info(f"  ✓ Quality Score: {quality_score:.1f}/100")
            
            return metrics
            
        except Exception as e:
            logger.error(f"❌ Failed to analyze mesh: {e}")
            return {'error': str(e)}
    
    @staticmethod
    def create_lod_pyramid(obj_path: str, output_dir: str, 
                          levels: list = None) -> list:
        """
        Create LOD (Level of Detail) hierarchy
        """
        if levels is None:
            levels = [100000, 50000, 25000, 10000, 5000]
        
        try:
            import trimesh
        except ImportError:
            logger.warning("⚠️ trimesh not installed, skipping LOD generation")
            return []
        
        obj_path = Path(obj_path)
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"🔻 Creating LOD pyramid for {obj_path.name}...")
        
        try:
            mesh = trimesh.load(str(obj_path))
            lod_files = []
            
            for idx, target_verts in enumerate(levels):
                # Skip if mesh already has fewer vertices
                if len(mesh.vertices) <= target_verts:
                    logger.info(f"  ⏭️  LOD{idx} skipped (mesh already small enough)")
                    continue
                
                lod_path = output_dir / f"{obj_path.stem}_LOD{idx}.obj"
                
                logger.info(f"  🔽 LOD{idx}: {target_verts:,} vertices...")
                
                # Simplify mesh
                simplified = mesh.simplify_quadric_decimation(target_verts)
                simplified.export(str(lod_path))
                
                # Return path relative to output_dir's parent (so includes "lod_models/" prefix)
                try:
                    parent_dir = output_dir.parent
                    relative_path = str(lod_path.relative_to(parent_dir))
                except ValueError:
                    # If relative_to fails, use lod_models/ prefix
                    relative_path = f"lod_models/{lod_path.name}"
                
                lod_files.append({
                    'level': idx,
                    'target_vertices': target_verts,
                    'actual_vertices': len(simplified.vertices),
                    'path': relative_path
                })
            
            logger.info(f"✅ Created {len(lod_files)} LOD levels")
            return lod_files
            
        except Exception as e:
            logger.error(f"❌ Failed to create LOD pyramid: {e}")
            return []


def process_model_post_photogrammetry(obj_path: str, 
                                      texture_path: str,
                                      output_dir: str) -> dict:
    """
    Complete post-processing pipeline after photogrammetry
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    logger.info("🚀 Starting post-processing pipeline...")
    
    results = {
        'success': True,
        'pbr_maps': {},
        'mesh_quality': {},
        'lod_levels': []
    }
    
    # 1. Generate PBR maps (only if we have a texture)
    if texture_path and Path(texture_path).exists():
        try:
            pbr_dir = output_dir / 'pbr_maps'
            results['pbr_maps'] = PBRMaterialGenerator.generate_pbr_maps(
                texture_path, 
                str(pbr_dir)
            )
            logger.info(f"✅ Generated {len(results['pbr_maps'])} PBR maps")
        except Exception as e:
            logger.error(f"❌ PBR generation failed: {e}")
            results['pbr_maps'] = {}
    else:
        logger.info("ℹ️  No texture file found, skipping PBR map generation")
        logger.info("   (PBR maps require texture extraction from USDZ)")
        results['pbr_maps'] = {}
    
    # 2. Validate mesh quality
    if obj_path and Path(obj_path).exists():
        try:
            results['mesh_quality'] = MeshOptimizer.validate_mesh_quality(obj_path)
            logger.info(f"✅ Mesh quality score: {results['mesh_quality'].get('quality_score', 0):.1f}/100")
        except Exception as e:
            logger.error(f"❌ Mesh validation failed: {e}")
            results['mesh_quality'] = {}
    
    # 3. Create LOD pyramid
    if obj_path and Path(obj_path).exists():
        try:
            lod_dir = output_dir / 'lod_models'
            results['lod_levels'] = MeshOptimizer.create_lod_pyramid(
                obj_path,
                str(lod_dir)
            )
            if results['lod_levels']:
                logger.info(f"✅ Created {len(results['lod_levels'])} LOD levels")
            else:
                logger.info("ℹ️  LOD generation skipped (mesh too small or trimesh not available)")
        except Exception as e:
            logger.error(f"❌ LOD generation failed: {e}")
            results['lod_levels'] = []
    
    logger.info("✅ Post-processing complete!")
    
    return results


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 4:
        print("Usage: python mesh_optimizer.py <obj_path> <texture_path> <output_dir>")
        sys.exit(1)
    
    obj_path = sys.argv[1]
    texture_path = sys.argv[2]
    output_dir = sys.argv[3]
    
    result = process_model_post_photogrammetry(obj_path, texture_path, output_dir)
    
    print(f"\n✅ Processing complete!")
    print(f"PBR Maps: {len(result['pbr_maps'])} generated")
    print(f"LOD Levels: {len(result['lod_levels'])} created")
