# AI-Driven CCTV Crime Analysis Dashboard for NSCDC (IntelWatch AI)

**Version 2.1.0 - Audio Alert Enhancement**

A professional real-time surveillance system powered by YOLOv11 deep learning model to detect and track suspicious behavior in CCTV footage for Nigeria Security & Civil Defence Corps (NSCDC). Enhanced with professional UI/UX, multi-source video input, audio alerts, and advanced configuration options.

## 🎯 Features

### Core Detection & Tracking
- **Real-Time Object Detection**: YOLOv11 nano model with 90+ FPS for efficient detection
- **Persistent Tracking**: ByteTrack algorithm maintains consistent object IDs across frames
- **Threat Detection**:
  - 🚶 **Loitering Detection**: Identifies individuals remaining in suspicious areas (configurable 5-120s)
  - 🚗 **Vehicle Monitoring**: Alerts on repeated vehicle presence (configurable 10-180s)
- **Confidence Tuning**: Adjustable detection confidence (0.1-1.0) for precision vs. recall optimization

### Professional UI/UX
- **NSCDC Branding**: Official navy blue header (#03063F) with gradient styling and gold accents
- **Tab-Based Interface**: Organized views for Analysis, Statistics, and Settings
- **Live Video Feed**: Prominent full-width video display with real-time bounding boxes and annotations
- **Quick Stats Dashboard**: Real-time metrics (people count, vehicle count, FPS) displayed below video
- **Styled Alerts**: Color-coded danger/success alerts with visual priority
- **Audio Alerts**: Optional beep sound with configurable cooldown for suspicious activities
- **Progress Tracking**: Real-time frame counter and analysis progress bar
- **Responsive Design**: Works seamlessly on desktop browsers

### Multi-Source Video Input
- **📁 Video Upload**: Support for MP4, AVI, MOV, MKV, FLV, WMV formats
  - Drag-and-drop interface
  - Temporary secure file handling
  - File size display and validation
- **🎥 Webcam Stream**: Live video capture from laptop camera
  - Real-time continuous monitoring
  - Instant activation for live analysis
- **📺 Codebase Video**: Pre-loaded CCTV sample for quick testing

### Advanced Configuration
- **Dynamic Settings Panel**: Sidebar sliders for real-time threshold adjustment
- **Audio Alert Toggle**: Enable/disable beep sound for threat detection (🔔 Enable Alert Sound checkbox)
- **Loitering Time**: Control sensitivity for person loitering detection (5-120s range)
- **Vehicle Alert Time**: Configure vehicle monitoring thresholds (10-180s range)
- **Confidence Threshold**: Adjust detection accuracy vs. false positive tradeoff
- **Performance Metrics**: View system capabilities and detection statistics

## 📋 Requirements

- **Python**: 3.10+
- **OS**: Windows, macOS, Linux
- **Camera/Webcam**: Required for webcam streaming feature (optional for video upload mode)
- **GPU**: Optional (CUDA recommended for faster inference)

### Dependencies

```
ultralytics>=8.0.0       # YOLOv11 object detection
streamlit>=1.53.0        # Web interface with improved image support
opencv-python>=4.5       # Video processing & webcam capture
numpy>=1.20              # Numerical operations
torch>=2.0.0             # Deep learning framework
torchvision>=0.15.0      # Computer vision utilities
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

### Usage Guide

#### 1. Select Input Source (Sidebar)
Choose one of three options:
- **📁 Upload Video File**: Click to upload your own video (MP4, AVI, MOV, MKV, FLV, WMV)
- **🎥 Webcam Stream**: Enable live analysis from your laptop camera
- **📺 Codebase Video**: Use the pre-loaded CCTV sample

#### 2. Configure Analysis Settings (Sidebar)

**Audio Alerts (NEW):**
- Toggle **🔔 Enable Alert Sound** to turn audio alerts ON/OFF
- When enabled: Beep plays once when threats detected (7-second cooldown between sounds)
- When disabled: Visual alerts still display normally, no audio plays

**Detection Thresholds:**
- **Loitering Time (People)**: Duration in seconds (5-120s, default 30s)
- **Vehicle Alert Time**: Duration in seconds (10-180s, default 60s)
- **Detection Confidence**: Accuracy level (0.1-1.0, default 0.4)

#### 3. Start Analysis
1. Click **▶️ Start Analysis** to begin processing
2. Watch the prominent full-width video feed display with:
   - **Green bounding boxes**: Detected people with ID labels
   - **Red bounding boxes**: Detected vehicles with ID labels
3. View real-time metrics below video: people count, vehicle count, FPS
4. Monitor alert section for suspicious activity and threat notifications

#### 4. Interpret Results
- **Green boxes**: Detected people with ID labels
- **Red boxes**: Detected vehicles with ID labels
- **⚠️ Alerts**: Flagged threats (loitering/suspicious vehicles)
- **✅ Status**: "No unusual activity detected" = all clear

#### 5. Stop Analysis
Click **⏹️ Stop Analysis** to end processing and view summary report

### Tab Reference

| Tab | Purpose |
|-----|---------|
| 🎬 **Analysis** | Real-time video feed and live threat detection |
| 📊 **Statistics** | System capabilities, detection classes, input sources |
| ⚙️ **Settings** | Configuration reference, system info, quick links |

## 🔧 Configuration

## 🔧 Configuration

### Audio Alert Settings

**Control**: 🔔 Enable Alert Sound (sidebar checkbox)
- **When ON**: Short beep plays when suspicious activity detected (once per 7-second cooldown)
- **When OFF**: No audio, but visual alerts continue displaying
- **Cooldown**: Prevents alert spam - minimum 7 seconds between sounds
- **Sound File**: `assets/alert.wav` (short, non-intrusive beep)
- **Behavior**: Works with both file upload and webcam modes

**Why Use Audio Alerts?**
- ✅ Draws immediate attention of security officer
- ✅ Prevents missing alerts during long monitoring sessions
- ✅ Configurable on/off toggle without app restart
- ✅ Cooldown mechanism prevents alert fatigue

### Threshold Settings

All settings are now **configurable via the sidebar** without code modifications:

| Setting | Range | Default | Purpose |
|---------|-------|---------|---------|
| **Loitering Time (People)** | 5-120s | 30s | Controls sensitivity of person loitering detection |
| **Vehicle Alert Time** | 10-180s | 60s | Controls sensitivity of vehicle monitoring |
| **Detection Confidence** | 0.1-1.0 | 0.4 | Higher = fewer false positives, Lower = more detections |

**Recommendation**: Start with defaults and adjust based on your specific surveillance needs

### Advanced Customization (Code Level)

To permanently modify defaults, edit [app.py](app.py):

```python
# Line 96-97: Default threshold values
person_threshold_sidebar = st.sidebar.slider(
    "Loitering Time (People)",
    min_value=5, max_value=120, value=30  # Change 30 to your default
)

# Line 102-105: Default vehicle time
vehicle_threshold_sidebar = st.sidebar.slider(
    "Vehicle Alert Time",
    min_value=10, max_value=180, value=60  # Change 60 to your default
)

# Line 110-112: Default confidence
conf_threshold = st.sidebar.slider(
    "Detection Confidence",
    min_value=0.1, max_value=1.0, value=0.4  # Change 0.4 to your default
)
```

### Supported Video Formats

- **Upload**: MP4, AVI, MOV, MKV, FLV, WMV
- **Webcam**: Any connected USB camera or built-in laptop camera
- **Codebase**: CCTV sample video in `video/` folder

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

**Version**: 2.1.0 (Audio Alert Enhancement)
**Last Updated**: February 2026  
**Tested On**: Python 3.10, Windows 11, Ubuntu 22.04
