# Public deployment

## Streamlit Community Cloud

1. Push `app.py` and `requirements.txt` to the app repository. Keep private
   model weights in a separate private GitHub repository; do not commit a
   token or the weights to a public app repository.
2. In Streamlit Community Cloud, sign in with the account that can access the
   app repository, create an app, and select its repository, branch, and
   `app.py` file.
3. In the app's settings, add these values under **Secrets**. Use a fine-grained
   GitHub token with read-only Contents access to the private model repository:

   ```toml
   MODEL_REPO = "owner/private-model-repo"
   MODEL_REF = "main"
   MODEL_FILE = "weights/best.pt"
   GITHUB_TOKEN = "github_pat_..."
   ```

   The token is only used server-side to download the model. Never commit it
   to the app repository. If `weights/best.pt` exists locally, the app uses it
   instead and does not need these secrets.
4. Choose Python 3.12 in the app's advanced settings, then deploy. If the app
   was already deployed with another Python version, delete and recreate it
   with Python 3.12 selected; Community Cloud does not change an existing
   app's Python version in place. Streamlit will provide the public app URL.
   The root-level `packages.txt` installs `libgl1`, a system dependency used
   by OpenCV on Community Cloud.

## Temporary public link with ngrok

This option runs the app and model on your computer and exposes them through an
ngrok tunnel. It is not an always-on cloud host; keep the computer and launcher
running while the link is in use.

### Run on Windows

1. Install Python dependencies from the project directory:

   ```powershell
   python -m pip install -r requirements.txt
   ```

2. Create an ngrok account and copy its auth token from
   <https://dashboard.ngrok.com/get-started/your-authtoken>.
3. Set the token for this PowerShell window and launch the app:

   ```powershell
   $env:NGROK_AUTHTOKEN = "YOUR_NGROK_AUTHTOKEN"
   python launch_public.py
   ```

4. Open the `Public app URL` printed in the terminal. Keep the terminal and
   computer running while anyone uses the link. Press Ctrl+C to stop both
   Streamlit and the ngrok tunnel.

The app accepts JPG, PNG, and WebP images up to 10 MB. The public link can be
used by anyone who has it, so do not upload private images or share the link
unintentionally. Never commit or share your ngrok auth token.
