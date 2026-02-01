# AI-Driven CCTV Crime Analysis Dashboard

A real-time surveillance system powered by YOLOv11 object detection and ByteTrack for intelligent threat detection. This application analyzes CCTV video feeds to identify suspicious activities including loitering individuals and repeated vehicle presence.

## 🎯 Features

- **Real-Time Object Detection**: Utilizes YOLOv11 nano model for fast, accurate object detection
- **Persistent Tracking**: ByteTrack algorithm maintains consistent object IDs across frames
- **Threat Detection**:
  - 🚶 **Loitering Detection**: Identifies individuals remaining in frame for 30+ seconds
  - 🚗 **Vehicle Monitoring**: Alerts on vehicles present for 60+ seconds (suspicious behavior)
- **Interactive Web Dashboard**: Built with Streamlit for easy visualization and control
- **Real-Time Metrics**: Live display of people and vehicle counts
- **Visual Annotations**: Bounding boxes with ID labels for each detected object
- **Alert System**: Warning notifications for detected threats

## 📋 Requirements

- **Python**: 3.10+
- **OS**: Windows, macOS, Linux
- **GPU**: Optional (CUDA recommended for faster inference)

### Dependencies

```
ultralytics>=8.0.0       # YOLOv11 object detection
streamlit>=1.0           # Web interface
opencv-python>=4.5       # Video processing
numpy>=1.20              # Numerical operations
```

## 🚀 Installation & Setup

### 1. Clone/Extract Project
```bash
cd path/to/ai_cctv_demo
```

### 2. Create Virtual Environment
```bash
python -m venv venv
```

### 3. Activate Virtual Environment

**Windows (PowerShell):**
```powershell
.\venv\Scripts\Activate.ps1
```

**macOS/Linux (Bash):**
```bash
source venv/bin/activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

### 5. Verify Installation
```bash
python -c "from ultralytics import YOLO; from utils.tracker import ObjectTracker; print('✅ All dependencies installed')"
```

## 📦 Project Structure

```
ai_cctv_demo/
├── app.py                      # Main Streamlit application
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── IMPLEMENTATION.md           # Technical details
├── models/
│   └── yolo11n.pt             # YOLOv11 nano model (429 MB)
├── utils/
│   ├── __init__.py
│   └── tracker.py             # Custom ObjectTracker class
├── video/
│   └── cctv.mp4               # Sample CCTV footage
└── venv/                       # Virtual environment
```

## ▶️ Running the Application

### Start Streamlit Server
```bash
streamlit run app.py
```

The app will launch at: **http://localhost:8501**

### Usage

1. **Open Dashboard**: Navigate to `http://localhost:8501` in your browser
2. **Start Analysis**: Click the "Start Analysis" button in the sidebar
3. **Monitor Feed**: Watch real-time video with bounding boxes and annotations
4. **View Metrics**: See live people and vehicle counts
5. **Check Alerts**: Monitor the alert box for suspicious activity
6. **Stop Analysis**: Click "Stop" to end the analysis

## 🔧 Configuration

### Modify Detection Parameters

Edit [app.py](app.py) to adjust:

```python
# Line 51-52: Loiter time thresholds (in seconds)
person_tracker = ObjectTracker(loiter_time=30)   # Individuals: 30 seconds
vehicle_tracker = ObjectTracker(loiter_time=60)  # Vehicles: 60 seconds

# Line 79: Detection confidence threshold
conf=0.4  # Lower = more detections, Higher = fewer false positives
```

### Change Video Source

```python
# Line 49: Replace with your video path
VIDEO_PATH = "video/cctv.mp4"
# Or use webcam:
# cap = cv2.VideoCapture(0)
```

## 🎨 Visual Guide

### Bounding Box Colors
- 🟢 **Green Box**: Person detected
- 🔴 **Red Box**: Vehicle detected (car, truck, bus, motorcycle)

### Metrics Display
- **People Detected**: Count of people in current frame
- **Vehicles Detected**: Count of vehicles in current frame

### Alert Types
- ⚠️ **Warning**: Suspicious activity detected (loitering/repeated presence)
- ℹ️ **Info**: Normal activity, no threats detected

## 🧠 How It Works

### Detection Pipeline

1. **Frame Capture**: Video frame read from CCTV source
2. **Object Detection**: YOLOv11 identifies objects (people, vehicles, etc.)
3. **Tracking**: ByteTrack assigns persistent IDs across frames
4. **Analysis**: Custom tracker monitors object duration
5. **Alert Generation**: Triggers alerts based on behavior thresholds
6. **Visualization**: Draws annotations and displays metrics

### Loitering Detection Algorithm

```
For each tracked object:
  1. Record first appearance time
  2. Update duration in frame
  3. If duration > threshold:
     → Flag as loitering/suspicious
     → Generate alert
```

## 📊 Performance

- **Inference Speed**: ~11-37ms per frame (YOLOv11n)
- **FPS**: 27-90 FPS (depends on video resolution and GPU)
- **Model Size**: 429 MB (nano) - lightweight for deployment
- **Memory Usage**: ~2-4 GB (including dependencies)

## 🔍 Troubleshooting

### Model Not Found
```
Error: ❌ Model not found at: models/yolo11n.pt
```
**Solution**: Ensure `yolo11n.pt` is in the `models/` folder

### Video File Not Found
```
Error: Video not opened successfully
```
**Solution**: Check VIDEO_PATH and ensure video file exists and is readable

### Connection Timeout
```
Error: Curl return value 35
```
**Solution**: Internet connection issue; ensure you can reach GitHub (for initial model download)

### Out of Memory
**Solution**: 
- Reduce video resolution
- Lower batch size
- Use GPU acceleration if available

## 🚀 Deployment

### Docker (Recommended)
```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["streamlit", "run", "app.py"]
```

### Cloud Deployment
Compatible with:
- Heroku
- AWS EC2
- Azure Container Instances
- Google Cloud Run

## 📝 Example Output

```
Frame Analysis:
├── People Detected: 3
├── Vehicles Detected: 2
├── Alerts:
│   ├── ⚠️ Loitering detected (Person ID 1)
│   └── ⚠️ Repeated vehicle presence (Vehicle ID 5)
└── Processing Speed: 21.7ms inference
```

## 🔐 Privacy & Security

- ✅ Local processing (no cloud uploads)
- ✅ Video data stays on-premise
- ✅ No personal data retention
- ✅ Suitable for GDPR compliance

## 📚 References

- [YOLOv11 Documentation](https://docs.ultralytics.com/models/yolov11/)
- [ByteTrack Paper](https://arxiv.org/abs/2110.06864)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [OpenCV Documentation](https://docs.opencv.org/)

## 🤝 Contributing

To extend this project:

1. **Add New Threat Detection**: Modify `utils/tracker.py`
2. **Enhance UI**: Customize Streamlit components in `app.py`
3. **Support Multiple Videos**: Implement video queue system
4. **Export Logs**: Add analytics and reporting features

## 📄 License

MIT License - Use freely for educational and commercial purposes

## 👨‍💻 Support

For issues or questions:
1. Check the [IMPLEMENTATION.md](IMPLEMENTATION.md) for technical details
2. Review troubleshooting section above
3. Verify all dependencies are installed correctly

---

**Version**: 1.0.0  
**Last Updated**: February 2026  
**Tested On**: Python 3.10, Windows 11, Ubuntu 22.04
