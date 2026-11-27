from io import BytesIO
from pathlib import Path

import streamlit as st
from PIL import Image, UnidentifiedImageError
from ultralytics import YOLO


MODEL_PATH = Path(__file__).parent / "weights" / "best.pt"
MAX_IMAGE_PIXELS = 25_000_000


@st.cache_resource
def load_model() -> YOLO:
    return YOLO(str(MODEL_PATH))


st.set_page_config(page_title="Safety Vest Detector", page_icon="🦺")
st.title("Safety Vest Detector")
st.write("Upload an image to detect safety vests and people without vests.")

if not MODEL_PATH.is_file():
    st.error(f"Model weights were not found at {MODEL_PATH}.")
    st.stop()

uploaded_image = st.file_uploader("Choose an image", type=["jpg", "jpeg", "png", "webp"])
confidence = st.slider("Confidence threshold", min_value=0.1, max_value=0.9, value=0.25, step=0.05)

if uploaded_image is not None:
    try:
        image = Image.open(BytesIO(uploaded_image.getvalue()))
        if image.width * image.height > MAX_IMAGE_PIXELS:
            st.error("This image is too large. Please upload an image with 25 megapixels or fewer.")
            st.stop()
        image = image.convert("RGB")
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        st.error("The uploaded file could not be decoded as a supported image.")
        st.stop()

    with st.spinner("Running detection..."):
        model = load_model()
        result = model.predict(image, conf=confidence, verbose=False)[0]

    annotated_image = Image.fromarray(result.plot()[:, :, ::-1])
    left, right = st.columns(2)
    with left:
        st.image(image, caption="Original image", use_container_width=True)
    with right:
        st.image(annotated_image, caption="Detections", use_container_width=True)

    detections = []
    if result.boxes is not None:
        for box in result.boxes:
            class_id = int(box.cls[0].item())
            detections.append(
                {
                    "Class": result.names[class_id],
                    "Confidence": f"{float(box.conf[0].item()):.1%}",
                }
            )

    if detections:
        st.subheader(f"{len(detections)} detection(s)")
        for detection in detections:
            st.markdown(f"- **{detection['Class']}**: {detection['Confidence']}")
    else:
        st.info("No objects were detected above the selected confidence threshold.")
