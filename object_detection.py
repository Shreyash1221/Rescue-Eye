import cv2
import numpy as np
from datetime import datetime
import json

class ObjectDetector:
    def __init__(self, device='cpu'):
        self.device = device
        
        # Load YOLO model for object detection
        self.net = cv2.dnn.readNet('yolov3.weights', 'yolov3.cfg')
        
        # Load class names
        with open('coco.names', 'r') as f:
            self.classes = [line.strip() for line in f.readlines()]
        
        # Get output layer names
        layer_names = self.net.getLayerNames()
        self.output_layers = [layer_names[i - 1] for i in self.net.getUnconnectedOutLayers()]
        
        # Define colors for bounding boxes
        self.colors = np.random.uniform(0, 255, size=(len(self.classes), 3))
        
        # Classes we're interested in (people and animals)
        self.target_classes = ['person', 'dog', 'cat', 'bird', 'horse', 'sheep', 'cow', 
                              'elephant', 'bear', 'zebra', 'giraffe']
        
        # Detection log
        self.detections = []
    
    def detect_objects(self, frame):
        """
        Detect objects in a frame
        Returns: frame with bounding boxes, list of detected objects
        """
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
                    # Object detected
                    center_x = int(detection[0] * width)
                    center_y = int(detection[1] * height)
                    w = int(detection[2] * width)
                    h = int(detection[3] * height)
                    
                    # Rectangle coordinates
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
                
                # Only process target classes (people and animals)
                if label in self.target_classes:
                    color = self.colors[class_ids[i]]
                    
                    # Draw bounding box
                    cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
                    
                    # Draw label
                    label_text = f"{label}: {confidence:.2f}"
                    cv2.putText(frame, label_text, (x, y - 10), 
                              cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
                    
                    # Add to detected objects
                    detected_objects.append({
                        'class': label,
                        'confidence': confidence,
                        'bbox': [x, y, w, h],
                        'timestamp': datetime.now().isoformat()
                    })
                    
                    # Log detection
                    self.log_detection(label, confidence)
        
        return frame, detected_objects
    
    def log_detection(self, object_class, confidence):
        """Log detected object with timestamp"""
        detection = {
            'class': object_class,
            'confidence': confidence,
            'timestamp': datetime.now().isoformat()
        }
        self.detections.append(detection)
    
    def get_detection_report(self):
        """Generate a report of all detections"""
        return {
            'total_detections': len(self.detections),
            'detections': self.detections,
            'summary': self._generate_summary()
        }
    
    def _generate_summary(self):
        """Generate summary statistics"""
        summary = {}
        for detection in self.detections:
            obj_class = detection['class']
            if obj_class not in summary:
                summary[obj_class] = 0
            summary[obj_class] += 1
        return summary
    
    def save_report(self, filename='detection_report.json'):
        """Save detection report to file"""
        report = self.get_detection_report()
        with open(filename, 'w') as f:
            json.dump(report, f, indent=4)
        return filename


def main():
    """Main function to run the object detector"""
    detector = ObjectDetector(device='cpu')
    
    # Open camera
    cam = cv2.VideoCapture(0)
    
    print("Press 'q' to quit")
    print("Press 's' to save report")
    
    while True:
        success, frame = cam.read()
        
        if not success:
            print("Failed to read frame")
            break
        
        # Detect objects
        frame_with_detections, detected_objects = detector.detect_objects(frame)
        
        # Display frame
        cv2.imshow('Drone Camera Feed - Object Detection', frame_with_detections)
        
        # Display detection count
        if detected_objects:
            print(f"Detected {len(detected_objects)} objects: {[obj['class'] for obj in detected_objects]}")
        
        # Handle key press
        key = cv2.waitKey(1)
        if key == ord('q') or key == 27:  # 'q' or ESC
            break
        elif key == ord('s'):  # 's' to save report
            filename = detector.save_report()
            print(f"Report saved to {filename}")
    
    # Cleanup
    cam.release()
    cv2.destroyAllWindows()
    
    # Print final report
    report = detector.get_detection_report()
    print("\n=== Detection Report ===")
    print(f"Total detections: {report['total_detections']}")
    print("\nSummary:")
    for obj_class, count in report['summary'].items():
        print(f"  {obj_class}: {count}")


if __name__ == "__main__":
    main()
