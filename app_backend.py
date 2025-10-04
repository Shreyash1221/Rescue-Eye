from flask import Flask, render_template, Response, jsonify, request
from flask_cors import CORS
import cv2
import numpy as np
from datetime import datetime
import json
import base64

app = Flask(__name__)
CORS(app)

class DroneObjectDetector:
    def __init__(self):
        # Load YOLO model
        try:
            self.net = cv2.dnn.readNet('yolov3.weights', 'yolov3.cfg')
            
            # Load class names
            with open('coco.names', 'r') as f:
                self.classes = [line.strip() for line in f.readlines()]
            
            # Get output layer names
            layer_names = self.net.getLayerNames()
            self.output_layers = [layer_names[i - 1] for i in self.net.getUnconnectedOutLayers()]
            
            self.model_loaded = True
        except Exception as e:
            print(f"Error loading YOLO model: {e}")
            print("Using Haar Cascade as fallback...")
            self.model_loaded = False
            
            # Load Haar Cascade classifiers as fallback
            self.person_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_fullbody.xml')
            self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        # Target classes (people and animals)
        self.target_classes = ['person', 'dog', 'cat', 'bird', 'horse', 'sheep', 'cow', 
                              'elephant', 'bear', 'zebra', 'giraffe']
        
        # Detection log
        self.detections = []
        self.camera = None
        self.detection_active = False
        
        # Mission details
        self.mission_details = {}
    
    def detect_with_yolo(self, frame):
        """Detect objects using YOLO"""
        height, width, channels = frame.shape
        
        # Prepare the frame for YOLO
        blob = cv2.dnn.blobFromImage(frame, 0.00392, (416, 416), (0, 0, 0), True, crop=False)
        self.net.setInput(blob)
        outs = self.net.forward(self.output_layers)
        
        # Process detections
        class_ids = []
        confidences = []
        boxes = []
        
        for out in outs:
            for detection in out:
                scores = detection[5:]
                class_id = np.argmax(scores)
                confidence = scores[class_id]
                
                if confidence > 0.5:
                    center_x = int(detection[0] * width)
                    center_y = int(detection[1] * height)
                    w = int(detection[2] * width)
                    h = int(detection[3] * height)
                    
                    x = int(center_x - w / 2)
                    y = int(center_y - h / 2)
                    
                    boxes.append([x, y, w, h])
                    confidences.append(float(confidence))
                    class_ids.append(class_id)
        
        # Apply non-max suppression
        indexes = cv2.dnn.NMSBoxes(boxes, confidences, 0.5, 0.4)
        
        detected_objects = []
        
        if len(indexes) > 0:
            for i in indexes.flatten():
                x, y, w, h = boxes[i]
                label = str(self.classes[class_ids[i]])
                confidence = confidences[i]
                
                if label in self.target_classes:
                    # Draw bounding box
                    cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                    
                    # Draw label
                    label_text = f"{label}: {confidence:.2f}"
                    cv2.putText(frame, label_text, (x, y - 10), 
                              cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                    
                    detected_objects.append({
                        'class': label,
                        'confidence': confidence,
                        'bbox': [x, y, w, h]
                    })
        
        return frame, detected_objects
    
    def detect_with_cascade(self, frame):
        """Detect people using Haar Cascade (fallback)"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        detected_objects = []
        
        # Detect faces
        faces = self.face_cascade.detectMultiScale(gray, 1.1, 4)
        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(frame, 'Person (Face)', (x, y - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            detected_objects.append({
                'class': 'person',
                'confidence': 0.8,
                'bbox': [x, y, w, h]
            })
        
        # Detect full body
        bodies = self.person_cascade.detectMultiScale(gray, 1.1, 4)
        for (x, y, w, h) in bodies:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 0), 2)
            cv2.putText(frame, 'Person (Body)', (x, y - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)
            detected_objects.append({
                'class': 'person',
                'confidence': 0.8,
                'bbox': [x, y, w, h]
            })
        
        return frame, detected_objects
    
    def detect_objects(self, frame):
        """Main detection method"""
        if self.model_loaded:
            return self.detect_with_yolo(frame)
        else:
            return self.detect_with_cascade(frame)
    
    def generate_frames(self):
        """Generate video frames with object detection"""
        while True:
            if self.camera is None:
                break
            
            success, frame = self.camera.read()
            if not success:
                break
            
            if self.detection_active:
                frame, detected_objects = self.detect_objects(frame)
                
                # Log detections
                for obj in detected_objects:
                    self.log_detection(obj['class'], obj['confidence'])
            
            # Encode frame
            ret, buffer = cv2.imencode('.jpg', frame)
            frame = buffer.tobytes()
            
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
    
    def log_detection(self, object_class, confidence):
        """Log detected object"""
        detection = {
            'class': object_class,
            'confidence': confidence,
            'timestamp': datetime.now().isoformat()
        }
        
        # Avoid duplicate detections within 2 seconds
        if self.detections:
            last_detection = self.detections[-1]
            time_diff = (datetime.fromisoformat(detection['timestamp']) - 
                        datetime.fromisoformat(last_detection['timestamp'])).total_seconds()
            
            if time_diff < 2 and last_detection['class'] == object_class:
                return
        
        self.detections.append(detection)
    
    def get_report(self):
        """Generate detection report"""
        summary = {}
        for detection in self.detections:
            obj_class = detection['class']
            if obj_class not in summary:
                summary[obj_class] = 0
            summary[obj_class] += 1
        
        return {
            'mission_details': self.mission_details,
            'total_detections': len(self.detections),
            'detections': self.detections,
            'summary': summary
        }

# Global detector instance
detector = DroneObjectDetector()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/launch-mission', methods=['POST'])
def launch_mission():
    """Launch drone mission"""
    data = request.json
    detector.mission_details = {
        'state': data.get('state'),
        'district': data.get('district'),
        'city': data.get('city'),
        'start_time': datetime.now().isoformat()
    }
    return jsonify({'status': 'success', 'message': 'Mission launched'})

@app.route('/api/start-camera', methods=['POST'])
def start_camera():
    """Start camera feed"""
    try:
        detector.camera = cv2.VideoCapture(0)
        return jsonify({'status': 'success', 'message': 'Camera started'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/stop-camera', methods=['POST'])
def stop_camera():
    """Stop camera feed"""
    if detector.camera:
        detector.camera.release()
        detector.camera = None
    return jsonify({'status': 'success', 'message': 'Camera stopped'})

@app.route('/api/start-detection', methods=['POST'])
def start_detection():
    """Start object detection"""
    detector.detection_active = True
    return jsonify({'status': 'success', 'message': 'Detection started'})

@app.route('/api/stop-detection', methods=['POST'])
def stop_detection():
    """Stop object detection"""
    detector.detection_active = False
    return jsonify({'status': 'success', 'message': 'Detection stopped'})

@app.route('/api/video-feed')
def video_feed():
    """Video streaming route"""
    return Response(detector.generate_frames(),
                   mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/api/get-report', methods=['GET'])
def get_report():
    """Get detection report"""
    report = detector.get_report()
    return jsonify(report)

@app.route('/api/send-report', methods=['POST'])
def send_report():
    """Send report to rescue team"""
    report = detector.get_report()
    
    # Save report to file
    filename = f"rescue_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(filename, 'w') as f:
        json.dump(report, f, indent=4)
    
    # In production, this would send to a real rescue team system
    return jsonify({
        'status': 'success', 
        'message': 'Report sent to rescue team',
        'filename': filename
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
