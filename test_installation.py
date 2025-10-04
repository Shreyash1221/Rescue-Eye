"""
Test script to verify installation and camera access
Run this before using the main application
"""

import sys

def test_python_version():
    """Test Python version"""
    print("Testing Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} - OK")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} - Need Python 3.8+")
        return False

def test_opencv():
    """Test OpenCV installation"""
    print("\nTesting OpenCV...")
    try:
        import cv2
        print(f"✅ OpenCV {cv2.__version__} - OK")
        return True
    except ImportError:
        print("❌ OpenCV not installed")
        print("   Install with: pip install opencv-python")
        return False

def test_numpy():
    """Test NumPy installation"""
    print("\nTesting NumPy...")
    try:
        import numpy as np
        print(f"✅ NumPy {np.__version__} - OK")
        return True
    except ImportError:
        print("❌ NumPy not installed")
        print("   Install with: pip install numpy")
        return False

def test_camera():
    """Test camera access"""
    print("\nTesting camera access...")
    try:
        import cv2
        cam = cv2.VideoCapture(0)
        
        if not cam.isOpened():
            print("❌ Camera not accessible")
            print("   Make sure:")
            print("   - Camera is connected")
            print("   - No other app is using the camera")
            print("   - Camera permissions are granted")
            return False
        
        # Try to read a frame
        ret, frame = cam.read()
        cam.release()
        
        if ret:
            print("✅ Camera access - OK")
            return True
        else:
            print("❌ Camera read failed")
            return False
            
    except Exception as e:
        print(f"❌ Camera test error: {e}")
        return False

def test_haar_cascade():
    """Test Haar Cascade availability"""
    print("\nTesting Haar Cascade classifiers...")
    try:
        import cv2
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        body_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_fullbody.xml')
        
        if face_cascade.empty() or body_cascade.empty():
            print("❌ Haar Cascade classifiers not found")
            return False
        
        print("✅ Haar Cascade classifiers - OK")
        return True
    except Exception as e:
        print(f"❌ Haar Cascade test error: {e}")
        return False

def test_yolo_files():
    """Test YOLO model files"""
    print("\nTesting YOLO model files...")
    import os
    
    files = ['yolov3.weights', 'yolov3.cfg', 'coco.names']
    all_present = True
    
    for file in files:
        if os.path.exists(file):
            print(f"✅ {file} - Found")
        else:
            print(f"⚠️  {file} - Not found (optional)")
            all_present = False
    
    if not all_present:
        print("\n   YOLO files are optional but recommended for better detection")
        print("   Run: python setup_yolo.py")
    
    return True  # Not critical

def main():
    """Run all tests"""
    print("="*60)
    print("Drone Mission Control - Installation Test")
    print("="*60)
    
    results = []
    
    # Run tests
    results.append(("Python Version", test_python_version()))
    results.append(("OpenCV", test_opencv()))
    results.append(("NumPy", test_numpy()))
    results.append(("Camera Access", test_camera()))
    results.append(("Haar Cascade", test_haar_cascade()))
    results.append(("YOLO Files", test_yolo_files()))
    
    # Summary
    print("\n" + "="*60)
    print("Test Summary")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{name:20} {status}")
    
    print("\n" + "="*60)
    print(f"Tests Passed: {passed}/{total}")
    print("="*60)
    
    # Critical tests
    critical_tests = ["Python Version", "OpenCV", "NumPy", "Camera Access"]
    critical_passed = all(result for name, result in results if name in critical_tests)
    
    if critical_passed:
        print("\n✅ All critical tests passed!")
        print("   You can now run: python drone_detection.py")
    else:
        print("\n❌ Some critical tests failed!")
        print("   Please fix the issues above before running the application")
        print("\nQuick Fix:")
        print("   pip install opencv-python numpy")
    
    print("\n" + "="*60)
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()
