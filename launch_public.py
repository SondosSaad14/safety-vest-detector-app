import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from pyngrok import ngrok
from pyngrok.conf import PyngrokConfig


APP_DIR = Path(__file__).resolve().parent
PORT = int(os.environ.get("STREAMLIT_SERVER_PORT", "8501"))
LOCAL_URL = f"http://127.0.0.1:{PORT}/_stcore/health"


def wait_for_streamlit(process: subprocess.Popen, timeout: int = 90) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError("Streamlit exited before becoming ready.")
        try:
            with urllib.request.urlopen(LOCAL_URL, timeout=2) as response:
                if response.status == 200:
                    return
        except (urllib.error.URLError, TimeoutError):
            time.sleep(1)
    raise TimeoutError(f"Streamlit did not become ready within {timeout} seconds.")


def main() -> None:
    token = os.environ.get("NGROK_AUTHTOKEN")
    if not token:
        raise SystemExit(
            "Set NGROK_AUTHTOKEN to your ngrok auth token before launching. "
            "Get a token from https://dashboard.ngrok.com/get-started/your-authtoken"
        )

    process = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            str(APP_DIR / "app.py"),
            "--server.address",
            "127.0.0.1",
            "--server.port",
            str(PORT),
            "--server.headless",
            "true",
            "--server.maxUploadSize",
            "10",
        ],
        cwd=APP_DIR,
    )
    public_url = None
    try:
        wait_for_streamlit(process)
        tunnel = ngrok.connect(
            PORT,
            proto="http",
            pyngrok_config=PyngrokConfig(auth_token=token),
        )
        public_url = tunnel.public_url
        print(f"\nPublic app URL: {public_url}")
        print("Keep this window open while the app is in use. Press Ctrl+C to stop.")
        process.wait()
    finally:
        if public_url:
            ngrok.disconnect(public_url)
        ngrok.kill()
        if process.poll() is None:
            process.terminate()
            process.wait(timeout=10)


if __name__ == "__main__":
    main()
