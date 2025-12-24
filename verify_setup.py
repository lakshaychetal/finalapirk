#!/usr/bin/env python3
"""
System verification script for Photogrammetry Web Service
"""

import sys
import subprocess
import os
from pathlib import Path

def check_command(cmd, name):
    """Check if a command exists"""
    try:
        result = subprocess.run(['which', cmd], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {name}: {result.stdout.strip()}")
            return True
        else:
            print(f"❌ {name}: Not found")
            return False
    except Exception as e:
        print(f"❌ {name}: Error checking - {e}")
        return False

def check_python_version():
    """Check Python version"""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"✅ Python: {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"❌ Python: Version {version.major}.{version.minor} is too old (need 3.8+)")
        return False

def check_python_packages():
    """Check if required Python packages are installed"""
    try:
        import flask
        print(f"✅ Flask: {flask.__version__}")
    except ImportError:
        print("❌ Flask: Not installed")
        return False
    
    try:
        import flask_socketio
        print(f"✅ Flask-SocketIO: Installed")
    except ImportError:
        print("❌ Flask-SocketIO: Not installed")
        return False
    
    return True

def check_swift_features():
    """Check if Swift supports necessary features"""
    test_code = '''
import Foundation
import RealityKit

guard PhotogrammetrySession.isSupported else {
    print("NOT_SUPPORTED")
    exit(1)
}
print("SUPPORTED")
'''
    
    try:
        result = subprocess.run(
            ['swift', '-'],
            input=test_code,
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if 'SUPPORTED' in result.stdout:
            print("✅ Photogrammetry: Supported on this Mac")
            return True
        else:
            print("❌ Photogrammetry: Not supported on this Mac")
            print("   (Requires macOS 12+ with compatible hardware)")
            return False
    except Exception as e:
        print(f"❌ Photogrammetry: Error checking - {e}")
        return False

def check_directories():
    """Check if required directories exist or can be created"""
    dirs = ['uploads', 'processing', 'output', 'static', 'templates']
    all_ok = True
    
    for dir_name in dirs:
        dir_path = Path(dir_name)
        if dir_path.exists():
            print(f"✅ Directory '{dir_name}': Exists")
        else:
            try:
                dir_path.mkdir(parents=True, exist_ok=True)
                print(f"✅ Directory '{dir_name}': Created")
            except Exception as e:
                print(f"❌ Directory '{dir_name}': Cannot create - {e}")
                all_ok = False
    
    return all_ok

def check_files():
    """Check if required files exist"""
    files = {
        'app.py': 'Main Flask application',
        'photogrammetry_script.swift': 'Photogrammetry processing script',
        'requirements.txt': 'Python dependencies',
        'templates/index.html': 'Upload page template',
        'templates/status.html': 'Status page template',
        'static/css/style.css': 'CSS styles',
        'static/js/app.js': 'JavaScript frontend'
    }
    
    all_ok = True
    for file_path, description in files.items():
        if Path(file_path).exists():
            print(f"✅ {description}: Found")
        else:
            print(f"❌ {description}: Missing ({file_path})")
            all_ok = False
    
    return all_ok

def main():
    print("=" * 60)
    print("🔍 PHOTOGRAMMETRY WEB SERVICE - SYSTEM CHECK")
    print("=" * 60)
    print()
    
    checks = {
        "Python Version": check_python_version(),
        "Swift Compiler": check_command('swift', 'Swift'),
        "USD Tools (usdzip)": check_command('usdzip', 'usdzip'),
        "USD Tools (usdcat)": check_command('usdcat', 'usdcat'),
        "Image Tools (sips)": check_command('sips', 'sips'),
    }
    
    print()
    print("--- Python Packages ---")
    checks["Python Packages"] = check_python_packages()
    
    print()
    print("--- Photogrammetry Support ---")
    checks["Photogrammetry"] = check_swift_features()
    
    print()
    print("--- Directory Structure ---")
    checks["Directories"] = check_directories()
    
    print()
    print("--- Required Files ---")
    checks["Required Files"] = check_files()
    
    print()
    print("=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    passed = sum(checks.values())
    total = len(checks)
    
    for name, status in checks.items():
        status_icon = "✅" if status else "❌"
        print(f"{status_icon} {name}")
    
    print()
    print(f"Passed: {passed}/{total} checks")
    print()
    
    if passed == total:
        print("🎉 All checks passed! You're ready to start the server.")
        print()
        print("To start the server, run:")
        print("  ./start_server.sh")
        print()
        print("Or manually:")
        print("  source venv/bin/activate")
        print("  python3 app.py")
        return 0
    else:
        print("⚠️  Some checks failed. Please fix the issues above.")
        print()
        
        if not checks["Python Packages"]:
            print("To install Python packages:")
            print("  pip install -r requirements.txt")
            print()
        
        if not checks["Swift Compiler"]:
            print("To install Xcode Command Line Tools:")
            print("  xcode-select --install")
            print()
        
        return 1

if __name__ == '__main__':
    sys.exit(main())
