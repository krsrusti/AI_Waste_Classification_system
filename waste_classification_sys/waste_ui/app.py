import streamlit as st
import cv2
import numpy as np
from ultralytics import YOLO
from collections import Counter
import os

# -------------------------- 
# Page Config  
# --------------------------
st.set_page_config(page_title="Smart Waste Classifier", layout="centered")

# --------------------------
# Title
# --------------------------
st.markdown(
    "<h1 style='text-align:center;'>♻️ Smart Waste Classifier</h1>",
    unsafe_allow_html=True
)
st.markdown(
    "<p style='text-align:center;'>Upload an image to classify waste as Wet, Dry, or Sanitary.</p>",
    unsafe_allow_html=True
)

# --------------------------
# File Upload
# --------------------------
uploaded_file = st.file_uploader("Upload a waste image", type=["jpg", "jpeg", "png"])

# --------------------------
# Load Model
# --------------------------
# Use OS-independent path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "models", "best.pt")

# Check if model exists
if not os.path.exists(MODEL_PATH):
    st.error(f"Model file not found at {MODEL_PATH}")
else:
    model = YOLO(MODEL_PATH)

# --------------------------
# Class colors
# --------------------------
COLORS = {
    "wet": (0, 255, 0),           # Green
    "dry": (255, 0, 0),           # Blue
    "sanitary": (255, 105, 180),  # Pink
    "sanitary waste": (255, 105, 180),
    "sanitary_waste": (255, 105, 180),
}

# --------------------------
# Draw Mask Outline Function
# --------------------------
def draw_mask_outline(image, mask, color, thickness=3):
    mask = cv2.resize(mask, (image.shape[1], image.shape[0]))
    mask = (mask > 0.5).astype(np.uint8)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(image, contours, -1, color, thickness)
    return image

# --------------------------
# Main Processing
# --------------------------
if uploaded_file is not None and os.path.exists(MODEL_PATH):
    # Read image
    file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
    image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

    # Resize for display
    max_width = 600
    if image.shape[1] > max_width:
        scale = max_width / image.shape[1]
        image = cv2.resize(image, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)

    # Run inference
    results = model(image)
    annotated = image.copy()
    detected_classes = []

    for result in results:
        if result.masks is None:
            continue

        for i, mask in enumerate(result.masks.data):
            cls_id = int(result.boxes.cls[i])
            cls_name = result.names[cls_id].lower()
            detected_classes.append(cls_name)

            # Color
            color = COLORS.get(cls_name, (255, 255, 255))

            # Draw outline
            annotated = draw_mask_outline(annotated, mask.cpu().numpy(), color, thickness=3)

            # Add label
            x1, y1, _, _ = map(int, result.boxes.xyxy[i])
            cv2.putText(
                annotated,
                cls_name.capitalize(),
                (x1, max(y1 - 10, 25)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                color,
                2,
                cv2.LINE_AA
            )

    # Convert color for Streamlit
    annotated_rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)

    # Show Image
    st.image(annotated_rgb, caption="Detected Waste", width=600)

    # --------------------------
    # Summary Section
    # --------------------------
    st.markdown("### 🧾 Detection Summary")

    if detected_classes:
        counts = Counter(detected_classes)

        # Handle variations of sanitary names
        total_sanitary = counts.get("sanitary", 0) + counts.get("sanitary waste", 0) + counts.get("sanitary_waste", 0)

        summary = {
            "Wet Waste": counts.get("wet", 0),
            "Dry Waste": counts.get("dry", 0),
            "Sanitary Waste": total_sanitary
        }

        # Display neatly
        col1, col2, col3 = st.columns(3)
        col1.metric("🟢 Wet Waste", summary["Wet Waste"])
        col2.metric("🔵 Dry Waste", summary["Dry Waste"])
        col3.metric("🌸 Sanitary Waste", summary["Sanitary Waste"])
    else:
        st.info("No waste detected in the image.")
