"""
Enhanced Smart CCTV System with YOLOv8, GPS Tagging, and Supabase Logging
Detects humans using YOLOv8, enhances dark frames with CLAHE,
logs detections with GPS coordinates to Supabase database.
"""

import cv2
import numpy as np
from ultralytics import YOLO
import geocoder
import time
from datetime import datetime
from supabase import create_client, Client

# -------------------- Supabase Setup --------------------
SUPABASE_URL = 'https://xvdnpywvszwcvuijwfvz.supabase.co'
SUPABASE_KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Inh2ZG5weXd2c3p3Y3Z1aWp3ZnZ6Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjAxNjE1NzQsImV4cCI6MjA3NTczNzU3NH0.xhH0Qt7thDi0r3AhmmZ7FyIi1dEBXexvh4ZAZ0vPXy4'

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# -------------------- SmartCCTV Class --------------------
class SmartCCTV:
    def __init__(self, video_path="Coba4.mp4", detection_threshold=10, confidence_threshold=0.5):
        self.model = YOLO('yolov8n.pt')
        self.cap = cv2.VideoCapture(video_path)
        self.detection_threshold = detection_threshold
        self.confidence_threshold = confidence_threshold

        self.clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        self.location = self.get_location()

        self.is_detecting = False
        self.detection_start_time = None
        self.detection_duration = 0

        self.latest_frame = None
        self.latest_detections = []

        if not self.cap.isOpened():
            raise Exception(f"Could not open video source: {video_path}")

        print(f"[INFO] Video initialized: {video_path}")
        print(f"[INFO] Location: {self.location}")

    # -------------------- GPS --------------------
    def get_location(self):
        try:
            g = geocoder.ip('me')
            if g.latlng:
                return {'latitude': g.latlng[0], 'longitude': g.latlng[1]}
        except Exception as e:
            print(f"[WARN] Could not get location: {e}")
        return {'latitude': 0.0, 'longitude': 0.0}

    # -------------------- Frame Enhancement --------------------
    def enhance_frame(self, frame):
        lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        l_enhanced = self.clahe.apply(l)
        enhanced_lab = cv2.merge([l_enhanced, a, b])
        return cv2.cvtColor(enhanced_lab, cv2.COLOR_LAB2BGR)

    # -------------------- Database Logging --------------------
    def log_detection_to_db(self, object_type, confidence):
        try:
            data = {
                'timestamp': datetime.utcnow().isoformat(),
                'object_type': object_type,
                'confidence': float(confidence),
                'latitude': self.location['latitude'],
                'longitude': self.location['longitude']
            }
            response = supabase.table('detections').insert(data).execute()
            print(f"[DB] Logged detection: {object_type} ({confidence:.2f})")
            return response
        except Exception as e:
            print(f"[ERROR] Database insert failed: {e}")
            return None

    # -------------------- Human Detection --------------------
    def detect_humans(self, frame):
        results = self.model(frame, verbose=False)
        detections = []
        human_detected = False

        for result in results:
            for box in result.boxes:
                class_id = int(box.cls[0])
                confidence = float(box.conf[0])

                if class_id == 0 and confidence >= self.confidence_threshold:
                    human_detected = True
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    detections.append({
                        'bbox': [x1, y1, x2, y2],
                        'confidence': confidence,
                        'class': 'person'
                    })

        return human_detected, detections

    # -------------------- Draw Bounding Boxes --------------------
    def draw_detections(self, frame, detections):
        for det in detections:
            x1, y1, x2, y2 = det['bbox']
            confidence = det['confidence']
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            label = f"Person {confidence:.2f}"
            cv2.putText(frame, label, (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        return frame

    # -------------------- Frame Processing --------------------
    def process_frame(self):
        ret, frame = self.cap.read()
        if not ret:
            return None, False

        frame = cv2.resize(frame, (640, 480))
        enhanced_frame = self.enhance_frame(frame)

        human_detected, detections = self.detect_humans(enhanced_frame)

        if human_detected:
            if not self.is_detecting:
                self.detection_start_time = time.time()
                self.is_detecting = True
                print("[INFO] Human detected - started timer")
                self.log_detection_to_db('person', detections[0]['confidence'])
            else:
                self.detection_duration = time.time() - self.detection_start_time
        else:
            if self.is_detecting:
                print("[INFO] Human lost - resetting timer")
            self.is_detecting = False
            self.detection_duration = 0
            self.detection_start_time = None

        annotated_frame = self.draw_detections(frame.copy(), detections)
        cv2.putText(annotated_frame, f"Status: {'DETECTING' if human_detected else 'Monitoring'}",
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                    (0, 255, 0) if human_detected else (255, 255, 255), 2)

        if self.is_detecting:
            cv2.putText(annotated_frame, f"Duration: {self.detection_duration:.1f}s",
                        (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

        self.latest_frame = annotated_frame
        self.latest_detections = detections
        alarm_triggered = self.detection_duration >= self.detection_threshold
        return annotated_frame, alarm_triggered

    # -------------------- Cleanup --------------------
    def cleanup(self):
        self.cap.release()
        cv2.destroyAllWindows()
        print("[INFO] Video released and windows closed")
