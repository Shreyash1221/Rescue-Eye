# Drone Mission Control - Object Detection System

A disaster response system that uses drones with object detection to identify people and animals in distress during floods or earthquakes.

## Features

- **Location Selection**: Select State, District, and City for mission deployment
- **Real-time Object Detection**: Detect people and animals using OpenCV
- **Automatic Reporting**: Generate reports for rescue teams
- **Camera Feed**: Live drone camera feed with detection overlays

## Installation

### Prerequisites

- Python 3.8 or higher
- Webcam/Camera (simulates drone camera)

### Install Dependencies

```bash
pip install -r requirements.txt
```

## Usage

### Option 1: Standalone Python Script (Recommended)

This is the simplest way to run the application, similar to your emotion recognition example.

```bash
python drone_detection.py
```

**Controls:**
- **SPACE**: Toggle object detection ON/OFF
- **R**: Generate and save rescue report
- **Q or ESC**: Quit the application

**Steps:**
1. Run the script
2. Enter State, District, and City when prompted
3. Press SPACE to launch the mission
4. Camera will open automatically
5. Press SPACE to start/stop detection
6. Press R to generate a report for the rescue team
7. Press Q to quit

### Option 2: Web Application with Flask Backend

For a full web interface:

1. **Download YOLO weights** (optional, for better detection):
   ```bash
   # Download YOLOv3 weights
   wget https://pjreddie.com/media/files/yolov3.weights
   wget https://github.com/pjreddie/darknet/blob/master/cfg/yolov3.cfg
   wget https://github.com/pjreddie/darknet/blob/master/data/coco.names
   ```

2. **Start the Flask server**:
   ```bash
   python app_backend.py
   ```

3. **Open your browser** and navigate to:
   ```
   http://localhost:5000
   ```

## Detection Capabilities

The system can detect:

### People
- Persons in distress
- Stranded individuals

### Animals
- Dogs
- Cats
- Birds
- Horses
- Sheep
- Cows
- Elephants
- Bears
- Zebras
- Giraffes

## Detection Methods

### Primary: YOLO (You Only Look Once)
- High accuracy object detection
- Requires downloading model weights
- Can detect multiple object classes

### Fallback: Haar Cascade
- Built-in OpenCV classifiers
- No additional downloads required
- Focuses on person detection
- Lower accuracy but faster

## Report Generation

The system automatically generates reports containing:

- **Mission Details**: Location (State, District, City)
- **Timestamp**: When objects were detected
- **Detection Summary**: Count of each object type
- **Detailed Log**: Time-stamped list of all detections
- **Confidence Scores**: Detection accuracy

Reports are saved as text files with timestamp:
```
rescue_report_YYYYMMDD_HHMMSS.txt
```

## Project Structure

```
drone-mission-control/
│
├── drone_detection.py      # Standalone Python script (RECOMMENDED)
├── app_backend.py          # Flask backend server
├── object_detection.py     # Object detection module
├── index.html              # Web interface
├── styles.css              # Styling
├── app.js                  # Frontend JavaScript
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## Troubleshooting

### Camera Not Working
- Ensure your camera is connected and not being used by another application
- Try changing camera index in code: `cv2.VideoCapture(1)` instead of `cv2.VideoCapture(0)`

### YOLO Model Not Loading
- The system will automatically fall back to Haar Cascade detection
- For better accuracy, download YOLO weights (see Option 2 above)

### Low Detection Accuracy
- Ensure good lighting conditions
- Position camera to have clear view of subjects
- Consider downloading YOLO weights for improved detection

## Use Cases

1. **Flood Response**: Detect stranded people and animals during floods
2. **Earthquake Rescue**: Identify survivors in disaster zones
3. **Wildlife Monitoring**: Track animals in affected areas
4. **Search and Rescue**: Automated scanning of large areas

## Future Enhancements

- GPS integration for location tracking
- Real-time report transmission to rescue teams
- Thermal imaging support
- Multi-drone coordination
- AI-powered priority assessment
- Mobile app integration

## License

This project is for educational and disaster response purposes.

## Contact

For questions or support, please contact the development team.
