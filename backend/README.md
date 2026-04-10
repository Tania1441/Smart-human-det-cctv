# Smart CCTV System with YOLOv8

Enhanced human detection system with real-time GPS tagging, database logging, and live web dashboard.

## Features

- **YOLOv8 Detection**: State-of-the-art object detection for accurate human recognition
- **CLAHE Enhancement**: Contrast-limited adaptive histogram equalization for low-light environments
- **Live Camera Feed**: Uses system webcam (cv2.VideoCapture(0))
- **GPS Location Tagging**: Automatic geolocation using IP-based lookup
- **Supabase Database**: Cloud-based detection logging with timestamps and coordinates
- **Flask Dashboard**: Real-time video streaming and interactive map visualization
- **Detection Duration Tracking**: Configurable alarm threshold for sustained detections

## Architecture

```
backend/
├── human_recognition.py    # Core detection engine with YOLOv8
├── app.py                   # Flask web server
├── templates/
│   └── dashboard.html       # Web dashboard with Leaflet.js map
└── requirements.txt         # Python dependencies
```

## Installation

### 1. Install Python Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Environment Variables

The system uses Supabase for database storage. Environment variables are pre-configured in the project's `.env` file:

- `SUPABASE_URL`: Your Supabase project URL
- `SUPABASE_ANON_KEY`: Your Supabase anonymous key

### 3. Database Setup

The database schema is automatically created with the following table:

```sql
CREATE TABLE detections (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  timestamp timestamptz NOT NULL DEFAULT now(),
  object_type text NOT NULL DEFAULT 'person',
  confidence float NOT NULL DEFAULT 0.0,
  latitude float,
  longitude float,
  created_at timestamptz DEFAULT now()
);
```

## Usage

### Option 1: Run Standalone Detection (No Web Interface)

```bash
cd backend
python human_recognition.py
```

This will:
- Open your webcam
- Display live detection feed
- Log detections to database
- Trigger alarm after 10 seconds of continuous detection
- Press 'q' to quit

### Option 2: Run Web Dashboard (Recommended)

```bash
cd backend
python app.py
```

Then open your browser to: **http://localhost:5000**

The dashboard provides:
- Live video stream with bounding boxes
- Interactive map with detection markers
- Real-time statistics (total detections, confidence scores)
- Recent detection history

## Configuration

Edit parameters in `human_recognition.py`:

```python
cctv = SmartCCTV(
    camera_index=0,              # 0 for default webcam, 1 for external camera
    detection_threshold=10,      # Alarm after 10 seconds of detection
    confidence_threshold=0.5     # Minimum confidence (0-1) for valid detection
)
```

## API Endpoints

The Flask server provides the following endpoints:

- `GET /` - Dashboard UI
- `GET /video_feed` - Live MJPEG video stream
- `GET /api/detections` - JSON list of recent detections
- `GET /api/stats` - Detection statistics
- `GET /api/health` - System health check

## How It Works

### Detection Pipeline

1. **Frame Capture**: Reads frame from webcam
2. **CLAHE Enhancement**: Improves contrast for dark scenes
3. **YOLOv8 Inference**: Detects humans with confidence scores
4. **GPS Tagging**: Fetches approximate location via IP geolocation
5. **Database Logging**: Stores detection with timestamp and coordinates
6. **Duration Tracking**: Monitors continuous detection time
7. **Alarm Trigger**: Activates when threshold exceeded

### Database Schema

Each detection record includes:
- `timestamp`: When the detection occurred
- `object_type`: Type of object ('person')
- `confidence`: Detection confidence score (0-1)
- `latitude`: GPS latitude coordinate
- `longitude`: GPS longitude coordinate

### Map Visualization

The dashboard uses Leaflet.js to display:
- Marker for each detection location
- Popup with detection details (time, confidence, coordinates)
- Auto-zoom to fit all markers
- Real-time updates every 5 seconds

## Enhancements from Original

### Improvements over HumanRecAndAlarm.py:

1. **Better Detection**: YOLOv8 vs HOG descriptor
2. **Live Camera**: Webcam instead of video file
3. **Low-Light Support**: CLAHE enhancement for dark environments
4. **Location Tracking**: GPS coordinates for each detection
5. **Cloud Database**: Supabase instead of local MySQL
6. **Web Dashboard**: Modern UI with live streaming and maps
7. **Modular Design**: Separated concerns (detection vs web serving)

## Troubleshooting

### Camera Not Found
- Check that your webcam is connected
- Try changing `camera_index` to 1 or 2
- Verify camera permissions on your OS

### YOLOv8 Model Download
- On first run, YOLOv8 will download the `yolov8n.pt` model (~6MB)
- Requires internet connection
- Model is cached for future use

### Database Connection
- Verify `SUPABASE_URL` and `SUPABASE_ANON_KEY` in `.env`
- Check that the `detections` table exists
- Ensure Row Level Security policies allow inserts

### Low Detection Accuracy
- Adjust `confidence_threshold` (try 0.3 for more detections)
- Ensure adequate lighting
- CLAHE enhancement helps but may need parameter tuning

## Optional Enhancements

### Email Alerts

Add email notifications when alarm triggers:

```python
import smtplib
from email.mime.text import MIMEText

def send_alert_email():
    msg = MIMEText('Human detected for over 10 seconds!')
    msg['Subject'] = 'CCTV Alert'
    msg['From'] = 'your_email@example.com'
    msg['To'] = 'recipient@example.com'

    with smtplib.SMTP('smtp.gmail.com', 587) as server:
        server.starttls()
        server.login('your_email@example.com', 'your_password')
        server.send_message(msg)
```

### Sound Alerts

Add audio notification (requires `playsound` package):

```python
from playsound import playsound

if alarm_triggered:
    playsound('alarm.wav')
```

## License

Based on AfifHM/Smart-CCTV-Using-Face-and-Human-Detection
Enhanced with YOLOv8, Supabase, and modern web dashboard.
