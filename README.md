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

The model weights are loaded from `weights/best.pt`. Keep that file in the
repository so the app can start.

## Deploy publicly

For a shareable Streamlit Cloud link, push this project to a GitHub repository
and create an app at <https://share.streamlit.io/>. Select the repository and
branch, set the app file to `app.py`, and deploy. The repository must include
`requirements.txt` and `weights/best.pt`.

For a temporary public link tunneled from your own computer, see
[DEPLOYMENT.md](DEPLOYMENT.md).
