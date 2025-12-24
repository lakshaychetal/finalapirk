"""
Enhanced photogrammetry pipeline
Adds preprocessing and post-processing to the main workflow
"""

import os
import sys
import json
import subprocess
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(__file__))

def run_preprocessing(input_folder: str, job_id: str, update_callback=None) -> dict:
    """
    Run advanced image preprocessing before photogrammetry
    
    TEMPORARILY DISABLED: cv2.imwrite strips EXIF metadata causing photogrammetry to crash
    """
    logger.warning("⚠️ Preprocessing temporarily disabled (causes EXIF metadata loss)")
    return {'success': False, 'folder': input_folder, 'report': {}}


def run_preprocessing_OLD(input_folder: str, job_id: str, update_callback=None) -> dict:
    """
    Run advanced image preprocessing before photogrammetry
    Returns preprocessed folder path and quality report
    """
    try:
        from image_preprocessing import preprocess_images_for_photogrammetry
        
        if update_callback:
            update_callback(progress=8, message='🔬 Analyzing image quality...')
        
        # Create preprocessed folder
        preprocessed_folder = os.path.join(os.path.dirname(input_folder), f"{job_id}_preprocessed")
        
        logger.info(f"Running preprocessing: {input_folder} -> {preprocessed_folder}")
        
        # Run preprocessing
        result = preprocess_images_for_photogrammetry(
            input_folder=input_folder,
            output_folder=preprocessed_folder,
            target_count=50,  # Process up to 50 best images
            min_quality=55.0,  # Minimum quality threshold
            fast_mode=True  # Use fast mode to skip expensive MSR processing (5x faster)
        )
        
        if not result['success']:
            logger.error(f"Preprocessing failed: {result.get('error')}")
            return {'success': False, 'folder': input_folder}
        
        if update_callback:
            avg_quality = result.get('average_quality', 0)
            update_callback(
                progress=12,
                message=f'✅ {result["processed_count"]} images ready (quality: {avg_quality:.0f}/100)'
            )
        
        return {
            'success': True,
            'folder': preprocessed_folder,
            'report': result
        }
        
    except ImportError as e:
        logger.warning(f"⚠️ Preprocessing module not available: {e}")
        logger.warning("Installing required packages...")
        
        # Try to install dependencies
        try:
            subprocess.check_call([
                sys.executable, '-m', 'pip', 'install',
                'opencv-python', 'scikit-image', 'numpy'
            ])
            logger.info("✅ Dependencies installed, retry preprocessing")
            return run_preprocessing(input_folder, job_id, update_callback)
        except:
            logger.warning("❌ Could not install dependencies, skipping preprocessing")
            return {'success': False, 'folder': input_folder}
            
    except Exception as e:
        logger.error(f"❌ Preprocessing error: {e}")
        return {'success': False, 'folder': input_folder}


def run_postprocessing(output_folder: str, texture_path: str = None, job_id: str = None, update_callback=None) -> dict:
    """
    Run post-processing after photogrammetry
    Generates PBR maps, LOD levels, and validates quality
    """
    try:
        from mesh_optimizer import process_model_post_photogrammetry
        
        if update_callback:
            update_callback(progress=92, message='🎨 Generating PBR materials...')
        
        # Find the OBJ file
        output_path = Path(output_folder)
        obj_files = list(output_path.glob('*.obj'))
        
        if not obj_files:
            logger.warning("⚠️ No OBJ file found for post-processing")
            return {'success': False, 'reason': 'no_obj_file'}
        
        obj_path = str(obj_files[0])
        
        # Use provided texture or search for one
        if not texture_path or not Path(texture_path).exists():
            texture_files = list(output_path.glob('extracted_texture.*')) + \
                          list(output_path.glob('*.jpg')) + \
                          list(output_path.glob('*.png'))
            texture_path = str(texture_files[0]) if texture_files else None
        
        if texture_path:
            logger.info(f"Running post-processing with texture: {Path(texture_path).name}")
        else:
            logger.info("Running post-processing without texture (LOD only)")
        
        logger.info(f"Processing OBJ: {obj_path}")
        
        # Run post-processing
        result = process_model_post_photogrammetry(
            obj_path=obj_path,
            texture_path=texture_path,
            output_dir=output_folder
        )
        
        if update_callback:
            pbr_count = len(result.get('pbr_maps', {}))
            lod_count = len(result.get('lod_levels', []))
            update_callback(
                progress=96,
                message=f'✅ Enhanced: {pbr_count} PBR maps, {lod_count} LOD levels'
            )
        
        return result
        
    except ImportError as e:
        logger.warning(f"⚠️ Post-processing module not available: {e}")
        return {'success': False, 'reason': 'module_not_available'}
        
    except Exception as e:
        logger.error(f"❌ Post-processing error: {e}")
        return {'success': False, 'error': str(e)}


def get_enhanced_swift_script() -> str:
    """
    Return path to enhanced Swift script if available
    Falls back to original script
    """
    script_dir = Path(__file__).parent
    
    # Check if enhanced script should be used
    if USE_ENHANCED_SCRIPT:
        # Try enhanced script first
        enhanced_script = script_dir / 'photogrammetry_enhanced.swift'
        if enhanced_script.exists():
            logger.info("✅ Using enhanced photogrammetry script")
            return str(enhanced_script)
    
    # Fall back to original
    original_script = script_dir / 'photogrammetry_script.swift'
    if original_script.exists():
        logger.info("ℹ️  Using original photogrammetry script (enhanced disabled)")
        return str(original_script)
    
    raise FileNotFoundError("No photogrammetry script found")


def save_processing_report(output_folder: str, preprocessing_result: dict, 
                          postprocessing_result: dict):
    """
    Save comprehensive processing report
    """
    report = {
        'preprocessing': {
            'enabled': preprocessing_result.get('success', False),
            'images_analyzed': preprocessing_result.get('total_analyzed', 0),
            'images_used': preprocessing_result.get('processed_count', 0),
            'average_quality': preprocessing_result.get('average_quality', 0)
        },
        'postprocessing': {
            'enabled': postprocessing_result.get('success', False),
            'pbr_maps': len(postprocessing_result.get('pbr_maps', {})),
            'lod_levels': len(postprocessing_result.get('lod_levels', [])),
            'mesh_quality': postprocessing_result.get('mesh_quality', {})
        }
    }
    
    report_path = Path(output_folder) / 'processing_report.json'
    with open(report_path, 'w') as f:
        json.dump(report, f, indent=2)
    
    logger.info(f"📄 Processing report saved: {report_path}")
    
    # Also save detailed image quality report if preprocessing ran
    if preprocessing_result.get('success') and 'report' in preprocessing_result:
        quality_report_path = Path(output_folder) / 'image_quality_report.json'
        with open(quality_report_path, 'w') as f:
            json.dump(preprocessing_result['report'], f, indent=2)
        logger.info(f"📊 Image quality report saved: {quality_report_path}")


# Feature flags
ENABLE_PREPROCESSING = True
ENABLE_POSTPROCESSING = True
USE_ENHANCED_SCRIPT = False  # Set to False to use original script (enhanced script has macOS version compatibility issues)
