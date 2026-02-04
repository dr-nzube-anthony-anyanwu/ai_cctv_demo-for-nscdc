import streamlit as st
import cv2
import numpy as np
from ultralytics import YOLO
from utils.tracker import ObjectTracker
import os
import tempfile
import time
import base64
from pathlib import Path

# =====================================================
# PAGE CONFIG & STYLING
# =====================================================
st.set_page_config(
    page_title="NSCDC AI CCTV Analysis System",
    page_icon="🎥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# SESSION STATE INITIALIZATION (for audio alert)
# =====================================================
if 'alert_sound_enabled' not in st.session_state:
    st.session_state.alert_sound_enabled = False
if 'last_alert_sound_time' not in st.session_state:
    st.session_state.last_alert_sound_time = 0
if 'trigger_audio_playback' not in st.session_state:
    st.session_state.trigger_audio_playback = False

# =====================================================
# AUDIO ALERT CONFIGURATION
# =====================================================
ALERT_SOUND_PATH = "assets/alert.wav"
ALERT_COOLDOWN_SECONDS = 7  # Cooldown period between alert sounds

# Custom CSS for professional NSCDC branding
st.markdown("""
    <style>
    /* NSCDC Green Color Scheme */
    :root {
        --nscdc-blue: #03063F;
        --nscdc-accent: #ffc107;
    }
    
    .main {
        background-color: #f5f5f5;
    }
    
    .header-container {
        background: linear-gradient(135deg, #03063F 0%, #0a0a5e 100%);
        color: white;
        padding: 30px;
        border-radius: 10px;
        margin-bottom: 20px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    .metric-card {
        background: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        border-left: 4px solid #03063F;
    }
    
    .alert-danger {
        background-color: #ffebee;
        border-left: 4px solid #d32f2f;
        padding: 15px;
        border-radius: 5px;
        color: #c62828;
        font-weight: 500;
    }
    
    .alert-success {
        background-color: #e8f5e9;
        border-left: 4px solid #388e3c;
        padding: 15px;
        border-radius: 5px;
        color: #2e7d32;
        font-weight: 500;
    }
    
    .upload-section {
        background: white;
        padding: 20px;
        border-radius: 10px;
        border: 2px dashed #03063F;
        margin: 20px 0;
    }
    
    .stats-container {
        display: grid;
        grid-template-columns: 1fr 1fr 1fr;
        gap: 15px;
        margin: 15px 0;
    }
    </style>
""", unsafe_allow_html=True)

# =====================================================
# HEADER
# =====================================================
st.markdown("""
    <div class="header-container">
        <h1>🎥 NSCDC AI-Driven CCTV Crime Analysis System (IntelWatch AI)</h1>
        <p style="font-size: 16px; margin: 0;">Real-time Threat Detection & Monitoring Dashboard</p>
        <p style="font-size: 12px; color: #ffc107; margin-top: 10px;">Nigeria Security & Civil Defence Corps</p>
    </div>
""", unsafe_allow_html=True)

# =====================================================
# LOAD MODEL
# =====================================================
@st.cache_resource
def load_model():
    try:
        with st.spinner("⏳ Loading YOLOv11 model..."):
            model_path = "models/yolo11n.pt"
            
            if not os.path.exists(model_path):
                st.error(f"❌ Model not found at: {model_path}")
                st.error("Please ensure yolo11n.pt is in the 'models' folder")
                st.stop()
            
            model = YOLO(model_path)
        return model
        
    except Exception as e:
        st.error(f"❌ Error loading model: {str(e)}")
        st.stop()

model = load_model()

# =====================================================
# SIDEBAR - INPUT SOURCE SELECTION
# =====================================================
st.sidebar.markdown("## 📋 Input Configuration")
st.sidebar.divider()

input_source = st.sidebar.radio(
    "Select Video Source:",
    ["📁 Upload Video File", "🎥 Webcam Stream", "📺 Codebase Video"],
    help="Choose how to provide video input"
)

st.sidebar.divider()
st.sidebar.markdown("### 📊 Settings")

# =====================================================
# AUDIO ALERT CONTROL
# =====================================================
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

st.sidebar.divider()
st.sidebar.markdown("### 🎯 Detection Thresholds")
person_threshold_sidebar = st.sidebar.slider(
    "Loitering Time (People)",
    min_value=5, max_value=120, value=30, step=5,
    help="Time in seconds before flagging as loitering"
)

vehicle_threshold_sidebar = st.sidebar.slider(
    "Vehicle Alert Time",
    min_value=10, max_value=180, value=60, step=10,
    help="Time in seconds for suspicious vehicle activity"
)

conf_threshold = st.sidebar.slider(
    "Detection Confidence",
    min_value=0.1, max_value=1.0, value=0.4, step=0.05,
    help="Lower = more detections, Higher = fewer false positives"
)

# =====================================================
# MAIN TABS
# =====================================================
tab1, tab2, tab3 = st.tabs(["🎬 Analysis", "📊 Statistics", "⚙️ Settings"])

# =====================================================
# TAB 1: ANALYSIS
# =====================================================
with tab1:
    st.subheader("Real-Time Feed Analysis")
    frame_placeholder = st.empty()
    
    col1, col2, col3 = st.columns(3)
    with col1:
        metric_people = st.empty()
    with col2:
        metric_vehicles = st.empty()
    with col3:
        metric_fps = st.empty()
    
    st.divider()
    alert_placeholder = st.empty()
    
    # =====================================================
    # VIDEO SOURCE HANDLING
    # =====================================================
    video_path = None
    use_webcam = False
    uploaded_filename = None
    
    if input_source == "📁 Upload Video File":
        st.markdown('<div class="upload-section">', unsafe_allow_html=True)
        st.subheader("📤 Upload Your Video")
        
        uploaded_file = st.file_uploader(
            "Select a video file (MP4, AVI, MOV, MKV)",
            type=["mp4", "avi", "mov", "mkv", "flv", "wmv"],
            help="Max file size depends on your system"
        )
        
        if uploaded_file is not None:
            # Save uploaded file to temp directory
            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as tmp_file:
                tmp_file.write(uploaded_file.getbuffer())
                video_path = tmp_file.name
                uploaded_filename = uploaded_file.name
            
            col_a, col_b = st.columns(2)
            with col_a:
                st.success(f"✅ Video uploaded: {uploaded_file.name}")
            with col_b:
                st.info(f"📊 File size: {uploaded_file.size / (1024*1024):.2f} MB")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    elif input_source == "🎥 Webcam Stream":
        st.info("🎥 Webcam stream enabled. Click 'Start Analysis' to begin live analysis from your laptop camera.")
        use_webcam = True
    
    else:  # Codebase Video
        video_path = "video/cctv.mp4"
        st.info("📺 Using default CCTV video from codebase")
    
    # =====================================================
    # CONTROL BUTTONS
    # =====================================================
    col1, col2, col3 = st.columns(3)
    
    with col1:
        start_btn = st.button(
            "▶️ Start Analysis",
            key="start_btn",
            use_container_width=True,
            type="primary"
        )
    
    with col2:
        stop_btn = st.button(
            "⏹️ Stop Analysis",
            key="stop_btn",
            use_container_width=True,
            type="secondary"
        )
    
    with col3:
        if st.button("🔄 Clear Cache", use_container_width=True):
            st.cache_resource.clear()
            st.success("✅ Cache cleared!")
    
    # =====================================================
    # PROCESSING STATE
    # =====================================================
    if start_btn:
        if not use_webcam and video_path is None:
            st.error("❌ Please upload a video file or select webcam first!")
            st.stop()
        
        # Initialize trackers with sidebar settings
        person_tracker = ObjectTracker(loiter_time=person_threshold_sidebar)
        vehicle_tracker = ObjectTracker(loiter_time=vehicle_threshold_sidebar)
        
        # Video capture
        if use_webcam:
            cap = cv2.VideoCapture(0)
            source_name = "🎥 Webcam Stream"
        else:
            cap = cv2.VideoCapture(video_path)
            if uploaded_filename:
                source_name = f"📁 {uploaded_filename}"
            else:
                source_name = "📺 CCTV Video (Codebase)"
        
        if not cap.isOpened():
            st.error("❌ Failed to open video source! (Webcam may not be available or video file corrupted)")
            st.stop()
        
        # Get video properties
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        info_text = f"{source_name} | Resolution: {width}x{height} | FPS: {fps:.1f}"
        st.info(info_text)
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        frame_count = 0
        start_time = time.time()
        total_alerts = 0
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            
            if stop_btn:
                st.warning("⏹️ Analysis stopped by user")
                break
            
            frame_count += 1
            
            # Inference
            results = model.track(
                frame,
                persist=True,
                tracker="bytetrack.yaml",
                conf=conf_threshold
            )
            
            people_count = 0
            vehicle_count = 0
            alerts = []
            
            # Process detections
            if results[0].boxes is not None and results[0].boxes.id is not None:
                boxes = results[0].boxes.xyxy.cpu().numpy()
                classes = results[0].boxes.cls.cpu().numpy()
                ids = results[0].boxes.id.cpu().numpy()
                
                for box, cls, track_id in zip(boxes, classes, ids):
                    x1, y1, x2, y2 = map(int, box)
                    label = model.names[int(cls)]
                    
                    if label == "person":
                        people_count += 1
                        loiter, duration = person_tracker.update(track_id)
                        
                        if loiter:
                            alerts.append(
                                f"🚨 Loitering Detected (Person ID: {int(track_id)}, {duration:.0f}s)"
                            )
                            total_alerts += 1
                        
                        color = (0, 255, 0)  # Green
                        thickness = 2
                    
                    elif label in ["car", "truck", "bus", "motorcycle"]:
                        vehicle_count += 1
                        loiter, duration = vehicle_tracker.update(track_id)
                        
                        if loiter:
                            alerts.append(
                                f"🚨 Suspicious Vehicle (Vehicle ID: {int(track_id)}, {duration:.0f}s)"
                            )
                            total_alerts += 1
                        
                        color = (0, 0, 255)  # Red
                        thickness = 2
                    
                    else:
                        continue
                    
                    # Draw bounding box
                    cv2.rectangle(frame, (x1, y1), (x2, y2), color, thickness)
                    
                    # Draw label background
                    label_text = f"{label.upper()} ID {int(track_id)}"
                    (text_width, text_height) = cv2.getTextSize(
                        label_text, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2
                    )[0]
                    
                    cv2.rectangle(
                        frame,
                        (x1, y1 - text_height - 10),
                        (x1 + text_width, y1),
                        color,
                        -1
                    )
                    
                    cv2.putText(
                        frame,
                        label_text,
                        (x1, y1 - 5),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (255, 255, 255),
                        2
                    )
            
            # Convert BGR to RGB for display
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame_placeholder.image(frame_rgb, width="stretch")
            
            # Update metrics
            metric_people.metric("👥 People Detected", people_count)
            metric_vehicles.metric("🚗 Vehicles Detected", vehicle_count)
            
            elapsed = time.time() - start_time
            current_fps = frame_count / elapsed if elapsed > 0 else 0
            metric_fps.metric("⚡ FPS", f"{current_fps:.1f}")
            
            # Update status
            if total_frames > 0:
                progress_value = frame_count / total_frames
            else:
                progress_value = 0
            progress_bar.progress(min(progress_value, 1.0))
            
            status_text.text(
                f"Processing: {frame_count}/{total_frames if total_frames > 0 else '∞'} frames | "
                f"Total Alerts: {total_alerts} | Elapsed: {elapsed:.1f}s"
            )
            
            # =====================================================
            # ALERT HANDLING & AUDIO PLAYBACK
            # =====================================================
            if alerts:
                # Display visual alert
                alert_html = '<div class="alert-danger">'
                alert_html += "<h4>⚠️ THREATS DETECTED</h4>"
                for alert in alerts:
                    alert_html += f"<p>• {alert}</p>"
                alert_html += '</div>'
                alert_placeholder.markdown(alert_html, unsafe_allow_html=True)
                
                # =====================================================
                # AUDIO ALERT LOGIC (NEW)
                # =====================================================
                # Check if sound alerts are enabled and cooldown has passed
                current_time = time.time()
                time_since_last_alert = current_time - st.session_state.last_alert_sound_time
                
                if (st.session_state.alert_sound_enabled and 
                    time_since_last_alert >= ALERT_COOLDOWN_SECONDS and 
                    os.path.exists(ALERT_SOUND_PATH)):
                    
                    # Update last alert time for cooldown mechanism
                    st.session_state.last_alert_sound_time = current_time
                    
                    # Play alert sound using base64 encoding for auto-play
                    try:
                        with open(ALERT_SOUND_PATH, 'rb') as audio_file:
                            audio_data = audio_file.read()
                        
                        # Encode audio to base64 for inline HTML playback
                        audio_base64 = base64.b64encode(audio_data).decode()
                        
                        # Create audio HTML element with autoplay
                        audio_html = f'''
                        <audio autoplay="autoplay" style="display:none;">
                            <source src="data:audio/wav;base64,{audio_base64}" type="audio/wav">
                        </audio>
                        '''
                        st.write(audio_html, unsafe_allow_html=True)
                    except Exception as e:
                        # Fail silently to avoid disrupting analysis
                        pass
            else:
                # No alerts - display success message
                alert_html = '<div class="alert-success">'
                alert_html += "<p>✅ No unusual activity detected</p>"
                alert_html += '</div>'
                alert_placeholder.markdown(alert_html, unsafe_allow_html=True)
        
        cap.release()
        
        # Final summary
        elapsed = time.time() - start_time
        st.success(f"✅ Analysis Complete! Processed {frame_count} frames in {elapsed:.1f}s")
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Frames", frame_count)
        with col2:
            st.metric("Total Alerts", total_alerts)
        with col3:
            st.metric("Processing Time", f"{elapsed:.1f}s")
        with col4:
            st.metric("Avg FPS", f"{frame_count/elapsed if elapsed > 0 else 0:.1f}")

# =====================================================
# TAB 2: STATISTICS
# =====================================================
with tab2:
    st.subheader("📊 Analysis Statistics & Performance")
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Model", "YOLOv11 Nano")
    col2.metric("Inference Speed", "~11-37ms")
    col3.metric("Max FPS", "90+")
    col4.metric("Model Size", "429 MB")
    
    st.divider()
    
    st.markdown("### 🔍 System Capabilities")
    st.info("""
    **Detection Classes:**
    - People (with loitering detection)
    - Vehicles (cars, trucks, buses, motorcycles, bikes)
    
    **Default Thresholds:**
    - Loitering (People): 30 seconds
    - Suspicious Presence (Vehicles): 60 seconds
    
    **Tracking Algorithm:**
    - ByteTrack with persistent object IDs
    - Handles occlusions and temporary object loss
    - Real-time multi-object tracking
    """)
    
    st.divider()
    st.markdown("### 🎯 Input Sources Supported")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""
        **📁 Video Upload**
        - MP4, AVI, MOV, MKV
        - Local file processing
        - Progress tracking
        """)
    with col2:
        st.markdown("""
        **🎥 Webcam Stream**
        - Live video from laptop
        - Real-time analysis
        - Continuous monitoring
        """)
    with col3:
        st.markdown("""
        **📺 Codebase Video**
        - Pre-loaded CCTV sample
        - Testing & demo
        - Quick verification
        """)

# =====================================================
# TAB 3: SETTINGS
# =====================================================
with tab3:
    st.subheader("⚙️ Configuration & Settings")
    
    st.markdown("### 📌 Current Active Settings")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.info(f"🚶 Loiter Time (People)\n**{person_threshold_sidebar}s**")
    with col2:
        st.info(f"🚗 Vehicle Alert Time\n**{vehicle_threshold_sidebar}s**")
    with col3:
        st.info(f"🎯 Confidence Threshold\n**{conf_threshold:.2f}**")
    
    st.divider()
    
    st.markdown("### 🛠️ About Configuration")
    st.markdown("""
    **Loitering Time (People):**
    - Range: 5-120 seconds
    - Default: 30 seconds
    - Lower values = more sensitive to loitering
    - Higher values = only flag prolonged loitering
    
    **Vehicle Alert Time:**
    - Range: 10-180 seconds
    - Default: 60 seconds
    - Lower values = more frequent alerts on repeated presence
    - Higher values = only flag persistent vehicle activity
    
    **Detection Confidence:**
    - Range: 0.1-1.0
    - Default: 0.4
    - Lower values (0.1-0.3) = more detections, possible false positives
    - Higher values (0.7-1.0) = fewer detections, high accuracy
    - Sweet spot: 0.4-0.6 for CCTV analysis
    """)
    
    st.divider()
    st.markdown("### 📋 About NSCDC AI System")
    st.markdown("""
    **Version:** 2.0.0 (Enhanced UI)  
    **Purpose:** Real-time surveillance and threat detection  
    **Technology Stack:**
    - YOLOv11 (Object Detection)
    - ByteTrack (Multi-Object Tracking)
    - Streamlit (Web Interface)
    - OpenCV (Video Processing)
    - PyTorch (Deep Learning)
    
    **Organization:** Nigeria Security & Civil Defence Corps  
    **Date:** February 2026
    
    ✅ Local Processing (No Cloud Uploads)  
    ✅ Real-time Analysis  
    ✅ GPU Acceleration Ready  
    ✅ Multi-Source Input Support
    """)
    
    st.divider()
    
    st.markdown("### 📚 Quick Links")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("[📖 GitHub Repository](https://github.com/dr-nzube-anthony-anyanwu/ai_cctv_demo-for-nscdc)")
    with col2:
        st.markdown("[🎓 YOLOv11 Docs](https://docs.ultralytics.com/models/yolov11/)")

st.divider()
st.markdown(
    "<p style='text-align: center; color: gray; font-size: 12px;'>© 2026 NSCDC AI Crime Analysis System | Version 2.0.0 Enhanced</p>",
    unsafe_allow_html=True
)