import cv2
import numpy as np
from datetime import datetime

# Mission configuration
mission_config = {
    'state': '',
    'district': '',
    'city': ''
}

# Detection log
detections = []

def configure_mission():
    """Configure mission location"""
    print("=== Drone Mission Control ===")
    print("\nConfigure Mission Location:")
    
    mission_config['state'] = input("Enter State: ")
    mission_config['district'] = input("Enter District: ")
    mission_config['city'] = input("Enter City: ")
    
    print(f"\nMission configured for: {mission_config['city']}, {mission_config['district']}, {mission_config['state']}")
    print("\nPress SPACE to launch mission...")
    input()

def load_yolo_model():
    """Load YOLO model for object detection"""
    try:
        # Load YOLO
        net = cv2.dnn.readNet('yolov3.weights', 'yolov3.cfg')
        
        # Load class names
        with open('coco.names', 'r') as f:
            classes = [line.strip() for line in f.readlines()]
        
        # Get output layer names
        layer_names = net.getLayerNames()
        output_layers = [layer_names[i - 1] for i in net.getUnconnectedOutLayers()]
        
        print("YOLO model loaded successfully!")
        return net, classes, output_layers, True
    except Exception as e:
        print(f"Could not load YOLO model: {e}")
        print("Using Haar Cascade for person detection...")
        return None, None, None, False

def detect_with_yolo(frame, net, classes, output_layers):
    """Detect objects using YOLO"""
    height, width, channels = frame.shape
    
    # Prepare frame for YOLO
    blob = cv2.dnn.blobFromImage(frame, 0.00392, (416, 416), (0, 0, 0), True, crop=False)
    net.setInput(blob)
    outs = net.forward(output_layers)
    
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
    target_classes = ['person', 'dog', 'cat', 'bird', 'horse', 'sheep', 'cow', 
                     'elephant', 'bear', 'zebra', 'giraffe']
    
    if len(indexes) > 0:
        for i in indexes.flatten():
            x, y, w, h = boxes[i]
            label = str(classes[class_ids[i]])
            confidence = confidences[i]
            
            if label in target_classes:
                # Draw bounding box
                color = (0, 255, 0) if label == 'person' else (0, 165, 255)
                cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
                
                # Draw label
                label_text = f"{label}: {confidence:.2f}"
                cv2.putText(frame, label_text, (x, y - 10), 
                          cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
                
                detected_objects.append({
                    'class': label,
                    'confidence': confidence,
                    'timestamp': datetime.now().strftime('%H:%M:%S')
                })
    
    return frame, detected_objects

def detect_with_cascade(frame):
    """Detect people using Haar Cascade (fallback)"""
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # Load Haar Cascade classifiers
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    body_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_fullbody.xml')
    
    detected_objects = []
    
    # Detect faces
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)
    for (x, y, w, h) in faces:
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        cv2.putText(frame, 'Person (Face)', (x, y - 10), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        detected_objects.append({
            'class': 'person',
            'confidence': 0.85,
            'timestamp': datetime.now().strftime('%H:%M:%S')
        })
    
    # Detect full body
    bodies = body_cascade.detectMultiScale(gray, 1.1, 3)
    for (x, y, w, h) in bodies:
        cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 0), 2)
        cv2.putText(frame, 'Person (Body)', (x, y - 10), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)
        detected_objects.append({
            'class': 'person',
            'confidence': 0.80,
            'timestamp': datetime.now().strftime('%H:%M:%S')
        })
    
    return frame, detected_objects

def log_detection(obj):
    """Log detected object"""
    # Avoid duplicate detections
    if detections and detections[-1]['class'] == obj['class']:
        return
    
    detections.append(obj)
    print(f"[{obj['timestamp']}] Detected: {obj['class']} (Confidence: {obj['confidence']:.2f})")

def generate_report():
    """Generate rescue report"""
    print("\n" + "="*50)
    print("RESCUE TEAM REPORT")
    print("="*50)
    print(f"\nMission Location: {mission_config['city']}, {mission_config['district']}, {mission_config['state']}")
    print(f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"\nTotal Detections: {len(detections)}")
    
    # Summary
    summary = {}
    for det in detections:
        obj_class = det['class']
        if obj_class not in summary:
            summary[obj_class] = 0
        summary[obj_class] += 1
    
    print("\nDetection Summary:")
    for obj_class, count in summary.items():
        print(f"  - {obj_class}: {count}")
    
    print("\nDetailed Log:")
    for det in detections:
        print(f"  [{det['timestamp']}] {det['class']} - Confidence: {det['confidence']:.2f}")
    
    print("\n" + "="*50)
    
    # Save to file
    filename = f"rescue_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    with open(filename, 'w') as f:
        f.write("RESCUE TEAM REPORT\n")
        f.write("="*50 + "\n\n")
        f.write(f"Mission Location: {mission_config['city']}, {mission_config['district']}, {mission_config['state']}\n")
        f.write(f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"\nTotal Detections: {len(detections)}\n\n")
        f.write("Detection Summary:\n")
        for obj_class, count in summary.items():
            f.write(f"  - {obj_class}: {count}\n")
        f.write("\nDetailed Log:\n")
        for det in detections:
            f.write(f"  [{det['timestamp']}] {det['class']} - Confidence: {det['confidence']:.2f}\n")
    
    print(f"\nReport saved to: {filename}")

def main():
    """Main function"""
    # Configure mission
    configure_mission()
    
    # Load detection model
    net, classes, output_layers, yolo_loaded = load_yolo_model()
    
    # Open camera (drone camera)
    cam = cv2.VideoCapture(0)
    
    if not cam.isOpened():
        print("Error: Could not open camera")
        return
    
    print("\n=== Drone Mission Launched ===")
    print("Camera: ON")
    print("\nControls:")
    print("  SPACE - Toggle Detection ON/OFF")
    print("  R - Generate Report")
    print("  Q or ESC - Quit")
    
    detection_active = False
    
    while True:
        success, frame = cam.read()
        
        if not success:
            print("Failed to read frame")
            break
        
        # Add mission info overlay
        cv2.putText(frame, f"Location: {mission_config['city']}, {mission_config['district']}", 
                   (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Detection status
        status_text = "Detection: ON" if detection_active else "Detection: OFF"
        status_color = (0, 255, 0) if detection_active else (0, 0, 255)
        cv2.putText(frame, status_text, (10, 60), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, status_color, 2)
        
        # Perform detection if active
        if detection_active:
            if yolo_loaded:
                frame, detected_objects = detect_with_yolo(frame, net, classes, output_layers)
            else:
                frame, detected_objects = detect_with_cascade(frame)
            
            # Log detections
            for obj in detected_objects:
                log_detection(obj)
        
        # Display frame
        cv2.imshow('Drone Camera Feed - Mission Control', frame)
        
        # Handle key press
        key = cv2.waitKey(1)
        
        if key == ord(' '):  # SPACE - Toggle detection
            detection_active = not detection_active
            status = "ON" if detection_active else "OFF"
            print(f"\nDetection turned {status}")
        
        elif key == ord('r') or key == ord('R'):  # R - Generate report
            generate_report()
        
        elif key == ord('q') or key == ord('Q') or key == 27:  # Q or ESC - Quit
            print("\nMission ended")
            break
    
    # Cleanup
    cam.release()
    cv2.destroyAllWindows()
    
    # Generate final report
    if detections:
        print("\nGenerating final report...")
        generate_report()

if __name__ == "__main__":
    main()
