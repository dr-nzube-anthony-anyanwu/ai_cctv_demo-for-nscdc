import streamlit as st
import cv2
import numpy as np
from ultralytics import YOLO
from utils.tracker import ObjectTracker

# -------------------------
# PAGE CONFIG
# -------------------------
st.set_page_config(
    page_title="AI-Driven CCTV Crime Analysis",
    layout="wide"
)

st.title("AI-Driven CCTV Crime Analysis Dashboard")
st.markdown("**Single-Location Demonstration**")

# -------------------------
# LOAD MODEL
# -------------------------
import os

@st.cache_resource
def load_model():
    try:
        st.info("⏳ Loading YOLOv11 model...")
        
        model_path = "models/yolo11n.pt"
        
        # Check if model file exists
        if not os.path.exists(model_path):
            st.error(f"❌ Model not found at: {model_path}")
            st.error("Please ensure yolo11n.pt is in the 'models' folder")
            st.stop()
        
        model = YOLO(model_path)
        st.success("✅ YOLOv11 model loaded successfully!")
        return model
        
    except Exception as e:
        st.error(f"❌ Error loading model: {str(e)}")
        st.stop()

model = load_model()

# -------------------------
# LOAD VIDEO
# -------------------------
VIDEO_PATH = "video/cctv4.mp4"
cap = cv2.VideoCapture(VIDEO_PATH)

# -------------------------
# TRACKERS
# -------------------------
person_tracker = ObjectTracker(loiter_time=30)
vehicle_tracker = ObjectTracker(loiter_time=60)

# -------------------------
# SIDEBAR
# -------------------------
st.sidebar.header("Controls")
start = st.sidebar.button("Start Analysis")
stop = st.sidebar.button("Stop")

# -------------------------
# PLACEHOLDERS
# -------------------------
frame_window = st.image([])
stats_col1, stats_col2 = st.columns(2)

alert_box = st.empty()

# -------------------------
# MAIN LOOP
# -------------------------
if start:
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        results = model.track(
            frame,
            persist=True,
            tracker="bytetrack.yaml",
            conf=0.4
        )

        people_count = 0
        vehicle_count = 0
        alerts = []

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
                            f"Loitering detected (Person ID {int(track_id)})"
                        )

                    color = (0, 255, 0)

                elif label in ["car", "truck", "bus", "motorcycle"]:
                    vehicle_count += 1
                    loiter, duration = vehicle_tracker.update(track_id)
                    if loiter:
                        alerts.append(
                            f"Repeated vehicle presence (Vehicle ID {int(track_id)})"
                        )

                    color = (255, 0, 0)
                else:
                    continue

                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                cv2.putText(
                    frame,
                    f"{label} ID {int(track_id)}",
                    (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    color,
                    2
                )

        # SHOW FRAME
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame_window.image(frame_rgb)

        # SHOW STATS
        stats_col1.metric("People Detected", people_count)
        stats_col2.metric("Vehicles Detected", vehicle_count)

        # SHOW ALERTS
        if alerts:
            alert_box.warning("\n".join(alerts))
        else:
            alert_box.info("No unusual activity detected")

        if stop:
            break

    cap.release()