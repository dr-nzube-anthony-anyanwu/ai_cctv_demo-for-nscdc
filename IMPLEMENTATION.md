# Implementation Details - AI-Driven CCTV Crime Analysis(IntelWatch AI)

**Version 2.1.0 - Audio Alert Enhancement**

Technical documentation for developers and system architects.

## 📐 Architecture Overview

```
┌──────────────────────────────────────────────────────────────┐
│              Streamlit Web Interface (V2.0.0)                │
│  ┌────────────────────────────────────────────────────────┐  │
│  │ Header: NSCDC Gradient (#03063F to #0a0a5e)           │  │
│  ├────────────────────────────────────────────────────────┤  │
│  │ Tabs: 🎬 Analysis | 📊 Statistics | ⚙️ Settings       │  │
│  ├────────────────────────────────────────────────────────┤  │
│  │ Sidebar: Input Source Selection (3 modes)             │  │
│  │          Settings: Loiter Time, Vehicle Time, Conf.   │  │
│  ├────────────────────────────────────────────────────────┤  │
│  │ Main Content: Full-Width Video Feed + Live Metrics    │  │
│  └────────────────────────────────────────────────────────┘  │
└───────────────────────┬──────────────────────────────────────┘
                        │
┌───────────────────────▼──────────────────────────────────────┐
│                    Video Input Module                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐       │
│  │ File Upload  │  │ Webcam Stream│  │Codebase Video│       │
│  │ (tempfile)   │  │(cv2.Cap(0))  │  │(local path)  │       │
│  └──────┬───────┘  └────────┬──────┘  └──────┬───────┘       │
│         └──────────────┬─────────────────────┘               │
│                        │                                      │
│         cv2.VideoCapture(source)                             │
└───────────────────────┬──────────────────────────────────────┘
                        │
┌───────────────────────▼──────────────────────────────────────┐
│              Frame Processing Pipeline                       │
│  Frame → YOLOv11 Detection → ByteTrack → ObjectTracker      │
└───────────────────────┬──────────────────────────────────────┘
                        │
         ┌──────────────┴──────────────┐
         │                             │
         ▼                             ▼
┌──────────────────────┐  ┌──────────────────────┐
│  YOLOv11 Detection   │  │  ByteTrack Tracking  │
│  (yolo11n.pt)        │  │  Algorithm           │
│  - Detect objects    │  │  - Assign IDs        │
│  - Get boxes/classes │  │  - Maintain state    │
│  - Confidence scores │  │  - Handle occlusion  │
└────────┬─────────────┘  └────────┬─────────────┘
         │                         │
         └────────────┬────────────┘
                      │
         ┌────────────▼────────────┐
         │                         │
         ▼                         ▼
┌──────────────────────┐  ┌──────────────────────┐
│ ObjectTracker        │  │ Annotation Engine    │
│ (utils/tracker.py)   │  │ (OpenCV + Streamlit) │
│ - Track per object   │  │ - Draw boxes (green/ │
│ - Duration calc.     │  │   red by class)      │
│ - Threshold compare  │  │ - Add labels & IDs   │
│ - Alert trigger      │  │ - RGB conversion     │
└────────┬─────────────┘  └────────┬─────────────┘
         │                         │
         └────────────┬────────────┘
                      │
        ┌─────────────▼──────────────┐
        │ Streamlit Display Updates  │
        │ - Video feed (full width)  │
        │ - Live metrics (3 cols)    │
        │ - Styled alerts (color)    │
        │ - Progress bar             │
        └────────────────────────────┘
```

## 🔌 Component Details

### 1. **app.py** - Main Application (V2.1.0: ~650 lines)

#### UI/UX Components

**Header Section:**
```python
st.markdown("""
    <div class="header-container">
        <h1>🎥 NSCDC AI-Driven CCTV Crime Analysis System</h1>
        ...
    </div>
""", unsafe_allow_html=True)
```
- Gradient background: #03063F → #0a0a5e (NSCDC navy blue)
- Official NSCDC branding and tagline
- Professional CSS styling

**Tab-Based Interface:**
```python
tab1, tab2, tab3 = st.tabs(["🎬 Analysis", "📊 Statistics", "⚙️ Settings"])

with tab1:
    # Main analysis feed with video and metrics
with tab2:
    # Statistics and system info
with tab3:
    # Configuration reference and settings
```

**Sidebar Configuration:**
```python
input_source = st.sidebar.radio(
    "Select Video Source:",
    ["📁 Upload Video File", "🎥 Webcam Stream", "📺 Codebase Video"]
)

person_threshold_sidebar = st.sidebar.slider(
    "Loitering Time (People)", 5, 120, 30, 5
)
vehicle_threshold_sidebar = st.sidebar.slider(
    "Vehicle Alert Time", 10, 180, 60, 10
)
conf_threshold = st.sidebar.slider(
    "Detection Confidence", 0.1, 1.0, 0.4, 0.05
)
```

#### Video Input Module (NEW in V2.0.0)

**Mode 1: File Upload**
```python
if input_source == "📁 Upload Video File":
    uploaded_file = st.file_uploader(
        "Select a video file",
        type=["mp4", "avi", "mov", "mkv", "flv", "wmv"]
    )
    
    if uploaded_file is not None:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as tmp_file:
            tmp_file.write(uploaded_file.getbuffer())
            video_path = tmp_file.name
```
- Uses `tempfile` module for secure temporary storage
- Supports 6 video formats
- File size validation and display

**Mode 2: Webcam Stream**
```python
elif input_source == "🎥 Webcam Stream":
    use_webcam = True
    cap = cv2.VideoCapture(0)  # Default laptop camera
```
- Real-time live streaming from device camera
- Instant activation without file upload

**Mode 3: Codebase Video**
```python
else:
    video_path = "video/cctv.mp4"
    cap = cv2.VideoCapture(video_path)
```
- Pre-loaded demo video for quick testing
#### Display Pipeline (Real-Time Rendering)

**Full-Width Video Feed:**
```python
# Main display area (prominent position)
frame_placeholder = st.empty()

# During processing loop:
frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
frame_placeholder.image(frame_rgb, width="stretch")
```
- Full-width video display with Streamlit
- Updates every frame in real-time
- Shows annotated video with bounding boxes

**Live Metrics (3 Columns Below Video):**
```python
col1, col2, col3 = st.columns(3)
with col1:
    metric_people = st.empty()      # Updates: people count
with col2:
    metric_vehicles = st.empty()    # Updates: vehicle count
with col3:
    metric_fps = st.empty()         # Updates: processing speed

# During loop:
metric_people.metric("👥 People Detected", people_count)
metric_vehicles.metric("🚗 Vehicles Detected", vehicle_count)
metric_fps.metric("⚡ FPS", f"{current_fps:.1f}")
```

**Annotation Engine (OpenCV):**
```python
for box, cls, track_id in zip(boxes, classes, ids):
    x1, y1, x2, y2 = map(int, box)
    label = model.names[int(cls)]
    
    # Color coding by class
    if label == "person":
        color = (0, 255, 0)  # Green: BGR format
    else:
        color = (0, 0, 255)  # Red: BGR format
    
    # Draw bounding box
    cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
    
    # Draw label background and text
    label_text = f"{label.upper()} ID {int(track_id)}"
    (text_width, text_height) = cv2.getTextSize(
        label_text, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2
    )[0]
    
    cv2.rectangle(
        frame,
        (x1, y1 - text_height - 10),
        (x1 + text_width, y1),
        color,
        -1  # Filled rectangle
    )
    
    cv2.putText(
        frame,
        label_text,
        (x1, y1 - 5),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (255, 255, 255),  # White text
        2
    )
```

**Styled Alerts:**
```python
if alerts:
    alert_html = '<div class="alert-danger">'
    alert_html += "<h4>⚠️ THREATS DETECTED</h4>"
    for alert in alerts:
        alert_html += f"<p>• {alert}</p>"
    alert_html += '</div>'
    alert_placeholder.markdown(alert_html, unsafe_allow_html=True)
else:
    alert_html = '<div class="alert-success">'
    alert_html += "<p>✅ No unusual activity detected</p>"
    alert_html += '</div>'
    alert_placeholder.markdown(alert_html, unsafe_allow_html=True)
```
- Red alerts (#ffebee background) for threats
- Green alerts (#e8f5e9 background) for clear status
- Real-time updates with CSS styling

**Audio Alert System (NEW in V2.0.0):**
```python
# Session state for audio alerts (initialized at app startup)
if "alert_sound_enabled" not in st.session_state:
    st.session_state.alert_sound_enabled = False
if "last_alert_time" not in st.session_state:
    st.session_state.last_alert_time = 0

# Sidebar toggle control
alert_sound_enabled = st.sidebar.checkbox(
    "🔔 Enable Alert Sound",
    value=st.session_state.alert_sound_enabled,
    help="Play beep sound when threats detected (7-second cooldown)"
)
st.session_state.alert_sound_enabled = alert_sound_enabled

# Audio playback logic (triggered when alerts detected)
if alerts and alert_sound_enabled:
    current_time = time.time()
    # Cooldown: 7 seconds minimum between sounds
    if current_time - st.session_state.last_alert_time > 7:
        try:
            # Load and play audio file
            with open("assets/alert.wav", "rb") as audio_file:
                audio_bytes = audio_file.read()
            st.audio(audio_bytes, format="audio/wav", autoplay=True)
            st.session_state.last_alert_time = current_time
        except FileNotFoundError:
            st.warning("⚠️ Alert sound file not found at assets/alert.wav")
```

**Implementation Details:**
- **Session State**: Stores `alert_sound_enabled` (boolean) and `last_alert_time` (timestamp)
- **Cooldown Mechanism**: 7-second minimum between audio plays prevents alert spam
- **Autoplay**: `autoplay=True` plays sound immediately without user interaction
- **Safety**: Wrapped in try-except for missing audio files
- **Performance**: Non-blocking; audio plays in background without halting video processing
- **User Control**: Toggle can be switched ON/OFF at any time during runtime

**Key Behaviors:**
| Scenario | Audio Plays | Visual Alert |
|----------|-----------|-------------|
| Threat detected + Toggle ON + Cooldown elapsed | ✅ Yes | ✅ Yes |
| Threat detected + Toggle OFF | ❌ No | ✅ Yes |
| Threat detected + Toggle ON + Cooldown not elapsed | ❌ No | ✅ Yes |
| No threats detected | N/A | ✅ Green (all-clear) |

**Progress Tracking:**
```python
progress_bar = st.progress(0)
status_text = st.empty()

# During loop:
progress_value = frame_count / total_frames
progress_bar.progress(min(progress_value, 1.0))
status_text.text(
    f"Processing: {frame_count}/{total_frames} frames | "
    f"Total Alerts: {total_alerts} | Elapsed: {elapsed:.1f}s"
)
```

#### Audio Alert System (NEW in V2.0.0)

**Session State Initialization:**
```python
# Initialize session state for audio alerts
if 'alert_sound_enabled' not in st.session_state:
    st.session_state.alert_sound_enabled = False
if 'last_alert_sound_time' not in st.session_state:
    st.session_state.last_alert_sound_time = 0

# Configuration
ALERT_SOUND_PATH = "assets/alert.wav"
ALERT_COOLDOWN_SECONDS = 7
```

**Sidebar Control:**
```python
st.sidebar.markdown("### 🔔 Alert Sound")
st.session_state.alert_sound_enabled = st.sidebar.checkbox(
    "Enable Alert Sound",
    value=st.session_state.alert_sound_enabled,
    help="Play a beep sound when suspicious activity is detected"
)

if st.session_state.alert_sound_enabled:
    st.sidebar.info("🔊 Alert sound is ON\n(Cooldown: 7 seconds between alerts)")
else:
    st.sidebar.info("🔇 Alert sound is OFF\n(Visual alerts still active)")
```

**Audio Playback Logic (During Alert Detection):**
```python
if alerts:
    # Display visual alert
    alert_html = '<div class="alert-danger">...'
    alert_placeholder.markdown(alert_html, unsafe_allow_html=True)
    
    # Audio alert with cooldown mechanism
    current_time = time.time()
    time_since_last_alert = current_time - st.session_state.last_alert_sound_time
    
    if (st.session_state.alert_sound_enabled and 
        time_since_last_alert >= ALERT_COOLDOWN_SECONDS and 
        os.path.exists(ALERT_SOUND_PATH)):
        
        # Update cooldown timer
        st.session_state.last_alert_sound_time = current_time
        
        # Play audio using base64 encoding
        try:
            with open(ALERT_SOUND_PATH, 'rb') as audio_file:
                audio_data = audio_file.read()
            
            audio_base64 = base64.b64encode(audio_data).decode()
            
            audio_html = f'''
            <audio autoplay="autoplay" style="display:none;">
                <source src="data:audio/wav;base64,{audio_base64}" type="audio/wav">
            </audio>
            '''
            st.write(audio_html, unsafe_allow_html=True)
        except Exception as e:
            # Fail silently to avoid disrupting analysis
            pass
```

**Key Features:**
- ✅ No external audio libraries required (uses Streamlit's HTML audio)
- ✅ Session state prevents rapid-fire sounds
- ✅ Cooldown mechanism enforces 7-second minimum between alerts
- ✅ Base64 encoding allows audio to play inline
- ✅ Non-blocking, safe for live demos
- ✅ Graceful error handling

---

### 2. **utils/tracker.py** - Object Tracker

```python
def update(self, track_id):
    current_time = time.time()
    
    # Record first appearance
    if track_id not in self.object_times:
        self.object_times[track_id] = current_time
    
    # Calculate duration in frame
    duration = current_time - self.object_times[track_id]
    
    # Check if threshold exceeded
    if duration > self.loiter_time:
        return True, duration      # (is_loitering, duration)
    
    return False, duration
```

**Logic:**
- First detection: Record timestamp
- Subsequent frames: Calculate elapsed time
- If elapsed > threshold: Flag as suspicious
- Returns tuple: (boolean, duration_in_seconds)

**Time Complexity:** O(1) - constant lookup/insertion

---

### 3. **YOLOv11 Model Details**

#### Model Architecture
- **Type**: Convolutional Neural Network (CNN)
- **Size**: Nano (429 MB) - optimized for speed
- **Architecture**: CSPDarknet backbone + PAFPN neck
- **Training Data**: COCO dataset (80 classes)

#### Supported Classes (Relevant)
```
0: person
2: car
3: motorbike
5: bus
7: truck
...
(Full 80 COCO classes supported)
```

#### Detection Output
```
results[0].boxes:
├── xyxy: [x1, y1, x2, y2]      Coordinates
├── conf: [0.9, 0.85, 0.92...]  Confidence scores
├── cls:  [0, 2, 0...]           Class IDs
└── id:   [1, 5, 3...]           Track IDs (ByteTrack)
```

#### ByteTrack Algorithm
- **Purpose**: Maintain consistent object IDs across frames
- **Method**: Kalman filter + Hungarian algorithm
- **Advantages**: 
  - Handles occlusions
  - Re-identifies objects after temporary loss
  - Low computational cost

---

## 🔄 Processing Pipeline

### Frame-by-Frame Processing

```
FRAME 1:
├── Read from video file
├── Run YOLOv11 detection
│   ├── 384x640 input
│   ├── Inference: 376ms
│   └── Detections: [person@95%, car@87%]
├── ByteTrack assignment
│   └── ID assignment: person→1, car→2
├── Threat analysis
│   ├── person_tracker.update(1) → (False, 0.5s)
│   └── vehicle_tracker.update(2) → (False, 0.3s)
├── Draw annotations
│   ├── Green box + "person ID 1"
│   └── Red box + "car ID 2"
└── Display in Streamlit

FRAME 2:
├── Same person appears (same position)
├── ByteTrack recognizes → ID 1 (same)
├── person_tracker.update(1) → (False, 1.5s)
├── Draw and display
└── Continue...

FRAME 31 (30 seconds later):
├── Person still visible
├── person_tracker.update(1) → (True, 30.5s) ← ALERT!
├── Alert added: "Loitering detected (Person ID 1)"
├── Draw with annotation
└── Display warning in UI
```

---

## 📊 Data Structures

### Frame Data Structure
```
Frame Buffer:
├── frame          : numpy.ndarray (height, width, 3) - BGR format
├── results        : ultralytics.Results object
│   └── boxes      : Detections object
│       ├── xyxy   : torch.Tensor (N, 4) - Coordinates
│       ├── conf   : torch.Tensor (N,) - Confidence scores
│       ├── cls    : torch.Tensor (N,) - Class indices
│       └── id     : torch.Tensor (N,) - Track IDs
├── alerts         : List[str] - Alert messages
├── metrics        : Dict - Detection counts
└── timestamp      : float - Frame timestamp
```

### Tracker State
```
ObjectTracker Instance:
├── object_times: {
│   1: 1706766719.245,    # Person 1 first seen at
│   2: 1706766723.891,    # Person 2 first seen at
│   5: 1706766721.340,    # Vehicle 5 first seen at
│   ...
│ }
└── loiter_time: 30  # Threshold in seconds
```

---

## ⚡ Performance Optimization

### 1. **Model Caching**
```python
@st.cache_resource  # Loaded once per session
def load_model():
    return YOLO("models/yolo11n.pt")
```
- Avoids reloading model on every page refresh
- ~1.5 second initialization time saved per refresh

### 2. **Frame Skipping** (Optional Enhancement)
```python
# Process every Nth frame for faster FPS
if frame_count % 2 == 0:  # Process every 2nd frame
    results = model.track(frame, ...)
```

### 3. **GPU Acceleration**
```python
# Automatically uses GPU if available (CUDA)
model = YOLO("models/yolo11n.pt")  # Detects GPU automatically
# Force CPU: model = YOLO("models/yolo11n.pt", device="cpu")
```

### 4. **Confidence Threshold**
```python
conf=0.4  # Lower threshold = more detections but slower
conf=0.7  # Higher threshold = fewer detections but faster
```

---

## 🐛 Error Handling

### Critical Points

#### 1. Model Loading
```python
if not os.path.exists(model_path):
    st.error("Model not found")
    st.stop()  # Halt execution
```

#### 2. Video Capture
```python
ret, frame = cap.read()
if not ret:
    break  # Exit loop if frame read fails
```

#### 3. Tracking Data
```python
if results[0].boxes is None:  # No detections
    continue

if results[0].boxes.id is None:  # No tracked objects
    continue
```

#### 4. Type Safety
```python
x1, y1, x2, y2 = map(int, box)  # Convert float to int for drawing
```

---

## 🔐 Confidence Threshold Analysis

### Sensitivity vs Specificity Trade-off

```
Confidence = 0.3 (Very Sensitive)
├── Pros: Catches more objects
├── Cons: Many false positives
└── Use: Low-stakes monitoring

Confidence = 0.4 (Balanced - DEFAULT)
├── Pros: Good balance
├── Cons: Moderate false positives
└── Use: General surveillance

Confidence = 0.7 (Very Specific)
├── Pros: Few false positives
├── Cons: May miss objects
└── Use: High-confidence alerts only
```

**Current Setting**: `conf=0.4`
- Good balance for CCTV analysis
- Avoids noise while catching most objects

---

## 📈 Scalability Considerations

### Single Frame Processing
- **Time**: ~35ms (preprocess: 11.6ms + inference: 326ms + postprocess: 4.3ms)
- **FPS**: 28.6 FPS (1000ms / 35ms)

### Multiple Camera Support
```python
# Potential enhancement
cameras = {
    "cam1": "video/cctv1.mp4",
    "cam2": "video/cctv2.mp4",
    "cam3": "video/cctv3.mp4"
}

for cam_id, video_path in cameras.items():
    process_video(cam_id, video_path)
```

### Batch Processing
```python
# Process multiple frames in batch
results = model.track(
    [frame1, frame2, frame3],  # List of frames
    persist=True
)
```

---

## 🚀 Enhancement Roadmap

### Phase 1: Core Features ✅
- [x] Single video analysis
- [x] Person detection
- [x] Vehicle detection
- [x] Loitering alerts

### Phase 2: Advanced Features
- [ ] Multi-camera support
- [ ] Anomaly detection (unusual paths)
- [ ] Heat mapping (high-activity zones)
- [ ] Data export (CSV/JSON reports)
- [ ] Web API (REST endpoints)

### Phase 3: Enterprise Features
- [ ] Database integration (PostgreSQL)
- [ ] Historical analysis
- [ ] Machine learning alert tuning
- [ ] Integration with security systems

---

## 📚 API Reference

### YOLOv11 Track Method
```python
model.track(
    source,              # Image, video, or stream
    conf=0.25,          # Object confidence threshold
    iou=0.45,           # NMS IOU threshold
    imgsz=640,          # Image size (or 384, 416)
    persist=True,       # Maintain track IDs
    tracker="bytetrack.yaml",  # Tracker config
    device=None,        # Device (auto-detect GPU)
    max_det=300,        # Max detections
    classes=None,       # Filter classes
    verbose=False       # Logging
)
```

### ObjectTracker.update()
```python
loiter_detected, duration = tracker.update(track_id)

# Returns:
# - loiter_detected: bool - True if object exceeded threshold
# - duration: float - Time in seconds since first detection
```

---

## 🔍 Debugging Guide

### Enable Verbose Output
```python
results = model.track(frame, verbose=True)
# Prints detailed detection info for each frame
```

### Check Model Weights
```python
model = YOLO("models/yolo11n.pt")
print(model.info())  # Model architecture and parameters
print(model.names)   # Class names
```

### Monitor Frame Properties
```python
print(f"Frame shape: {frame.shape}")  # (height, width, channels)
print(f"FPS: {cap.get(cv2.CAP_PROP_FPS)}")
print(f"Total frames: {int(cap.get(cv2.CAP_PROP_FRAME_COUNT))}")
```

### Verify Detections
```python
print(f"Boxes: {results[0].boxes.shape[0]}")  # Number of detections
print(f"Tracked IDs: {results[0].boxes.id}")  # Active track IDs
print(f"Classes: {results[0].boxes.cls}")     # Detected class indices
```

---

## 📋 Testing Checklist

- [ ] Model loads successfully
- [ ] Video file reads without errors
- [ ] Detection works (>0 objects in sample frame)
- [ ] Tracking persists IDs correctly
- [ ] Alerts trigger at correct thresholds
- [ ] UI updates in real-time
- [ ] No memory leaks (RAM stable over time)
- [ ] FPS remains consistent

---

## 🔗 Dependencies Deep Dive

### Ultralytics (YOLOv11)
- Version: 8.4.9+
- Purpose: Object detection & tracking
- Key modules: `YOLO`, `Results`, `Boxes`

### Streamlit
- Version: 1.53.1+
- Purpose: Web interface
- Key components: `st.image()`, `st.metric()`, `st.button()`

### OpenCV (cv2)
- Version: 4.13.0+
- Purpose: Video I/O and image processing
- Key functions: `VideoCapture`, `rectangle`, `putText`, `cvtColor`

### NumPy
- Version: 2.2.6+
- Purpose: Numerical operations
- Key operations: Array indexing, type conversion

---

## 📝 Configuration Reference

### app.py Configuration Variables
```python
LINE 49:   VIDEO_PATH = "video/cctv.mp4"      # Video source
LINE 51:   person_tracker = ObjectTracker(loiter_time=30)   # Seconds
LINE 52:   vehicle_tracker = ObjectTracker(loiter_time=60)  # Seconds
LINE 80:   conf=0.4                            # Confidence threshold
LINE 81:   tracker="bytetrack.yaml"            # Tracking algorithm
```

### Environment Variables (Optional)
```bash
CUDA_VISIBLE_DEVICES=0      # Force GPU 0
PYTHONUNBUFFERED=1          # Real-time logging
OMP_NUM_THREADS=8           # OpenMP threads
```

---

**Version**: 1.0.0  
**Last Updated**: February 2026  
**Maintainer**: AI-Driven CCTV Team
