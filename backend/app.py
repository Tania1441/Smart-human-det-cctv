"""
Flask Dashboard for Smart CCTV System
Provides live video stream and detection map visualization
"""

from flask import Flask, Response, render_template, jsonify
from flask_cors import CORS
import cv2
import numpy as np
from human_recognition import SmartCCTV
from supabase import create_client, Client

app = Flask(__name__)
CORS(app)

# -------------------- Supabase Setup --------------------
SUPABASE_URL = 'https://xvdnpywvszwcvuijwfvz.supabase.co'
SUPABASE_KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Inh2ZG5weXd2c3p3Y3Z1aWp3ZnZ6Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjAxNjE1NzQsImV4cCI6MjA3NTczNzU3NH0.xhH0Qt7thDi0r3AhmmZ7FyIi1dEBXexvh4ZAZ0vPXy4'

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# -------------------- CCTV Initialization --------------------
cctv_system = SmartCCTV(video_path="Coba4.mp4")

# -------------------- Video Stream --------------------
def create_error_frame(message):
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    cv2.putText(frame, message, (50, 240), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    return frame

def generate_frames():
    global cctv_system
    while True:
        try:
            frame, _ = cctv_system.process_frame()
            if frame is None:
                frame = create_error_frame("No frame available")
            ret, buffer = cv2.imencode('.jpg', frame)
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
        except Exception as e:
            print(f"[ERROR] Frame generation failed: {e}")
            frame = create_error_frame(str(e))
            ret, buffer = cv2.imencode('.jpg', frame)
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')

# -------------------- Flask Routes --------------------
@app.route('/')
def index():
    return render_template('dashboard.html')

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/api/detections')
def get_detections():
    try:
        response = supabase.table('detections').select('*').order('timestamp', desc=True).limit(100).execute()
        return jsonify({'success': True, 'detections': response.data, 'count': len(response.data)})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/stats')
def get_stats():
    try:
        all_data = supabase.table('detections').select('*').execute()
        total = len(all_data.data)
        if total == 0:
            return jsonify({'success': True, 'total_detections': 0, 'recent_detections': 0, 'average_confidence': 0})

        recent = supabase.table('detections').select('*').order('timestamp', desc=True).limit(10).execute()
        avg_conf = sum([d['confidence'] for d in all_data.data]) / total
        return jsonify({'success': True,
                        'total_detections': total,
                        'recent_detections': len(recent.data),
                        'average_confidence': round(avg_conf, 2)})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# -------------------- Run Server --------------------
if __name__ == '__main__':
    print("🚀 Flask Dashboard running on http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)
