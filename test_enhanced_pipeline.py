#!/usr/bin/env python3
"""
Test script for enhanced photogrammetry pipeline
Run this to verify all components are working
"""

import sys
import os
from pathlib import Path

def check_dependencies():
    """Check if all required packages are installed"""
    print("🔍 Checking dependencies...")
    
    required = {
        'cv2': 'opencv-python',
        'numpy': 'numpy',
        'skimage': 'scikit-image',
    }
    
    optional = {
        'trimesh': 'trimesh',
        'networkx': 'networkx'
    }
    
    missing = []
    optional_missing = []
    
    for module, package in required.items():
        try:
            __import__(module)
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package} (REQUIRED)")
            missing.append(package)
    
    for module, package in optional.items():
        try:
            __import__(module)
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ⚠️  {package} (optional)")
            optional_missing.append(package)
    
    if missing:
        print(f"\n❌ Missing required packages: {', '.join(missing)}")
        print(f"\nInstall with:")
        print(f"  pip install {' '.join(missing)}")
        return False
    
    if optional_missing:
        print(f"\n⚠️  Optional packages not installed: {', '.join(optional_missing)}")
        print(f"  These enable mesh optimization features")
        print(f"  Install with: pip install {' '.join(optional_missing)}")
    
    print("\n✅ All required dependencies installed!")
    return True


def test_preprocessing():
    """Test image preprocessing module"""
    print("\n" + "="*60)
    print("🧪 Testing Image Preprocessing")
    print("="*60)
    
    try:
        from image_preprocessing import ImageQualityAnalyzer, AdvancedImagePreprocessor
        print("✅ Module imports successful")
        
        # Test quality analyzer
        analyzer = ImageQualityAnalyzer()
        print("✅ ImageQualityAnalyzer initialized")
        
        # Test preprocessor
        preprocessor = AdvancedImagePreprocessor()
        print("✅ AdvancedImagePreprocessor initialized")
        
        print("\n✅ Preprocessing module working!")
        return True
        
    except Exception as e:
        print(f"\n❌ Preprocessing test failed: {e}")
        return False


def test_postprocessing():
    """Test mesh optimizer module"""
    print("\n" + "="*60)
    print("🧪 Testing Mesh Optimizer")
    print("="*60)
    
    try:
        from mesh_optimizer import PBRMaterialGenerator, MeshOptimizer
        print("✅ Module imports successful")
        
        # Test PBR generator
        pbr_gen = PBRMaterialGenerator()
        print("✅ PBRMaterialGenerator initialized")
        
        # Test mesh optimizer
        optimizer = MeshOptimizer()
        print("✅ MeshOptimizer initialized")
        
        print("\n✅ Post-processing module working!")
        return True
        
    except Exception as e:
        print(f"\n❌ Post-processing test failed: {e}")
        return False


def test_integration():
    """Test integration module"""
    print("\n" + "="*60)
    print("🧪 Testing Integration Module")
    print("="*60)
    
    try:
        from enhanced_pipeline import (
            get_enhanced_swift_script,
            ENABLE_PREPROCESSING,
            ENABLE_POSTPROCESSING
        )
        print("✅ Module imports successful")
        
        print(f"✅ Preprocessing enabled: {ENABLE_PREPROCESSING}")
        print(f"✅ Postprocessing enabled: {ENABLE_POSTPROCESSING}")
        
        # Check for Swift scripts
        script_path = get_enhanced_swift_script()
        print(f"✅ Swift script found: {Path(script_path).name}")
        
        print("\n✅ Integration module working!")
        return True
        
    except Exception as e:
        print(f"\n❌ Integration test failed: {e}")
        return False


def check_swift_scripts():
    """Check if Swift scripts are available"""
    print("\n" + "="*60)
    print("🔍 Checking Swift Scripts")
    print("="*60)
    
    script_dir = Path(__file__).parent
    
    scripts = {
        'photogrammetry_enhanced.swift': 'Enhanced script with adaptive settings',
        'photogrammetry_script.swift': 'Original photogrammetry script'
    }
    
    found = []
    for script, desc in scripts.items():
        script_path = script_dir / script
        if script_path.exists():
            print(f"  ✅ {script}")
            print(f"     {desc}")
            found.append(script)
        else:
            print(f"  ❌ {script}")
    
    if not found:
        print("\n❌ No Swift scripts found!")
        return False
    
    print(f"\n✅ Found {len(found)} Swift script(s)")
    return True


def print_summary(results):
    """Print test summary"""
    print("\n" + "="*60)
    print("📊 TEST SUMMARY")
    print("="*60)
    
    all_passed = all(results.values())
    
    for test, passed in results.items():
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"  {status}: {test}")
    
    print("\n" + "="*60)
    
    if all_passed:
        print("🎉 All tests passed! Enhanced pipeline is ready to use.")
        print("\nNext steps:")
        print("  1. Integrate enhanced_pipeline.py into app.py")
        print("  2. Restart your Flask server")
        print("  3. Upload images and test the full pipeline")
        print("\nSee ENHANCED_PIPELINE_GUIDE.md for integration instructions")
    else:
        print("⚠️  Some tests failed. Please fix issues before proceeding.")
        print("\nTroubleshooting:")
        print("  - Install missing dependencies with pip")
        print("  - Check ENHANCED_PIPELINE_GUIDE.md for requirements")
        print("  - Verify Swift scripts are in the correct location")
    
    return all_passed


def main():
    print("""
╔══════════════════════════════════════════════════════════════╗
║  Enhanced Photogrammetry Pipeline - Test Suite              ║
║  Version 1.0.0                                               ║
╚══════════════════════════════════════════════════════════════╝
    """)
    
    results = {}
    
    # Run tests
    results['Dependencies'] = check_dependencies()
    
    if results['Dependencies']:
        results['Preprocessing'] = test_preprocessing()
        results['Postprocessing'] = test_postprocessing()
        results['Integration'] = test_integration()
    else:
        print("\n⚠️  Skipping module tests due to missing dependencies")
        results['Preprocessing'] = False
        results['Postprocessing'] = False
        results['Integration'] = False
    
    results['Swift Scripts'] = check_swift_scripts()
    
    # Print summary
    success = print_summary(results)
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
