# Safety Vest Detector

A Streamlit app that detects safety vests and people without vests in an
uploaded image using a YOLO model.

## Run locally

1. Use a Python version supported by the dependencies; Python 3.12 is
   recommended.
2. Install the dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

3. Start the app:

   ```powershell
   python -m streamlit run app.py
   ```

The app loads local weights from `weights/best.pt` when available. For a
public deployment, keep the weights in a private GitHub repository and
configure the Streamlit secrets described in [DEPLOYMENT.md](DEPLOYMENT.md).

## Deploy publicly

For a shareable Streamlit Cloud link, push this project to a GitHub repository
and create an app at <https://share.streamlit.io/>. Select the repository and
branch, set the app file to `app.py`, configure the private-model secrets, and
deploy. The app repository needs `requirements.txt`; it does not need to
contain the model weights.

For a temporary public link tunneled from your own computer, see
[DEPLOYMENT.md](DEPLOYMENT.md).
