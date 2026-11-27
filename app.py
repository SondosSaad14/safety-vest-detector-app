import hashlib
import os
from pathlib import Path
import re
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from io import BytesIO

import streamlit as st
from PIL import Image, UnidentifiedImageError
from ultralytics import YOLO


MODEL_PATH = Path(__file__).parent / "weights" / "best.pt"
MAX_IMAGE_PIXELS = 25_000_000


def setting(name: str, default: str = "") -> str:
    return os.environ.get(name) or str(st.secrets.get(name, default)).strip()


def get_model_path() -> Path:
    if MODEL_PATH.is_file():
        return MODEL_PATH

    repository = setting("MODEL_REPO")
    model_file = setting("MODEL_FILE", "weights/best.pt")
    model_ref = setting("MODEL_REF", "main")
    token = setting("GITHUB_TOKEN")
    if not repository or not token:
        raise ValueError(
            "Local weights are missing. Configure MODEL_REPO and GITHUB_TOKEN "
            "in Streamlit secrets to download weights from a private GitHub repository."
        )
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository):
        raise ValueError("MODEL_REPO must use the owner/repository format.")
    if (
        not model_file
        or model_file.startswith(("/", "\\"))
        or "\\" in model_file
        or any(part in {"", ".", ".."} for part in model_file.split("/"))
    ):
        raise ValueError("MODEL_FILE must be a relative path inside the model repository.")

    cache_key = hashlib.sha256(
        f"{repository}@{model_ref}:{model_file}".encode("utf-8")
    ).hexdigest()[:16]
    cache_dir = Path(tempfile.gettempdir()) / "safety-vest-detector"
    cache_dir.mkdir(parents=True, exist_ok=True)
    cached_path = cache_dir / f"{cache_key}.pt"
    if cached_path.is_file():
        return cached_path

    encoded_file = urllib.parse.quote(model_file, safe="/")
    encoded_ref = urllib.parse.quote(model_ref, safe="")
    url = (
        f"https://api.github.com/repos/{repository}/contents/{encoded_file}"
        f"?ref={encoded_ref}"
    )
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github.raw",
            "Authorization": f"Bearer {token}",
            "User-Agent": "safety-vest-detector",
        },
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        weights = response.read()
    if not weights:
        raise ValueError("GitHub returned an empty model file.")

    with tempfile.NamedTemporaryFile(dir=cache_dir, delete=False) as temporary:
        temporary_path = Path(temporary.name)
        temporary.write(weights)
    try:
        temporary_path.replace(cached_path)
    finally:
        temporary_path.unlink(missing_ok=True)
    return cached_path


@st.cache_resource
def load_model() -> YOLO:
    return YOLO(str(get_model_path()))


st.set_page_config(page_title="Safety Vest Detector", page_icon="🦺")
st.title("Safety Vest Detector")
st.write("Upload an image to detect safety vests and people without vests.")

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
        try:
            model = load_model()
        except (OSError, ValueError, urllib.error.URLError) as error:
            st.error(f"Unable to load model weights: {error}")
            st.stop()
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
