import urllib.request
import os

def download_file(url, filename):
    """Download a file with progress"""
    print(f"Downloading {filename}...")
    
    def reporthook(count, block_size, total_size):
        percent = int(count * block_size * 100 / total_size)
        print(f"\rProgress: {percent}%", end='')
    
    try:
        urllib.request.urlretrieve(url, filename, reporthook)
        print(f"\n{filename} downloaded successfully!")
        return True
    except Exception as e:
        print(f"\nError downloading {filename}: {e}")
        return False

def setup_yolo():
    """Download YOLO model files"""
    print("="*50)
    print("YOLO Model Setup")
    print("="*50)
    print("\nThis will download the following files:")
    print("1. yolov3.weights (~240 MB)")
    print("2. yolov3.cfg")
    print("3. coco.names")
    print("\nNote: This may take several minutes depending on your internet speed.")
    
    response = input("\nDo you want to continue? (y/n): ")
    if response.lower() != 'y':
        print("Setup cancelled.")
        return
    
    # File URLs
    files = {
        'yolov3.weights': 'https://pjreddie.com/media/files/yolov3.weights',
        'yolov3.cfg': 'https://raw.githubusercontent.com/pjreddie/darknet/master/cfg/yolov3.cfg',
        'coco.names': 'https://raw.githubusercontent.com/pjreddie/darknet/master/data/coco.names'
    }
    
    # Download files
    for filename, url in files.items():
        if os.path.exists(filename):
            print(f"\n{filename} already exists. Skipping...")
            continue
        
        success = download_file(url, filename)
        if not success:
            print(f"Failed to download {filename}. You can download it manually from:")
            print(url)
    
    print("\n" + "="*50)
    print("Setup complete!")
    print("="*50)
    print("\nYou can now run the drone detection system with YOLO support.")
    print("Run: python drone_detection.py")

if __name__ == "__main__":
    setup_yolo()
