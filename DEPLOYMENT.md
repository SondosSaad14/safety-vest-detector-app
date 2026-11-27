# Public deployment

## Streamlit Community Cloud

1. Push the project to a GitHub repository. Include `app.py`,
   `requirements.txt`, and `weights/best.pt`.
2. Sign in to <https://share.streamlit.io/> with an account that can access the
   repository, then create a new app.
3. Select the repository and branch, set the app file path to `app.py`, and
   deploy. Streamlit will provide the public app URL.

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
