"""DataMedic desktop launcher.

Starts the Streamlit server in the background, shows the app in its own
window (no browser, no black console), and stops the server when you close it.
"""
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PORT = 8501
URL = f"http://localhost:{PORT}"
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def message(text):
    """Show a message box on Windows (this script has no console)."""
    if os.name == "nt":
        import ctypes
        ctypes.windll.user32.MessageBoxW(0, text, "DataMedic", 0x10)
    else:
        print(text)


def port_open(port):
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", port)) == 0


def start_server():
    python = sys.executable.replace("pythonw.exe", "python.exe")
    return subprocess.Popen(
        [
            python, "-m", "streamlit", "run", str(ROOT / "interface" / "app.py"),
            "--server.headless", "true",
            "--server.port", str(PORT),
            "--browser.gatherUsageStats", "false",
        ],
        cwd=ROOT,
        creationflags=NO_WINDOW,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def wait_until_ready(proc, seconds=60):
    for _ in range(seconds * 2):
        if proc.poll() is not None:      # server crashed
            return False
        if port_open(PORT):
            return True
        time.sleep(0.5)
    return False


def stop_server(proc):
    if proc.poll() is not None:
        return
    if os.name == "nt":
        subprocess.run(
            ["taskkill", "/PID", str(proc.pid), "/T", "/F"],
            creationflags=NO_WINDOW,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    else:
        proc.terminate()


def main():
    if port_open(PORT):
        message(f"Port {PORT} is already in use. Close the other DataMedic window and try again.")
        return

    try:
        import webview
    except ImportError:
        message("Missing package. Open a terminal in the project folder and run:\n\n"
                ".venv\\Scripts\\pip install pywebview")
        return

    proc = start_server()
    try:
        if not wait_until_ready(proc):
            message("DataMedic could not start.\n\nRun this in a terminal to see the error:\n"
                    "python -m streamlit run interface/app.py")
            return
        webview.create_window("DataMedic", URL, width=1280, height=800)
        webview.start()                  # blocks until the window is closed
    finally:
        stop_server(proc)


if __name__ == "__main__":
    main()
