"""
Desktop entry point for Shipping Label Merger.

Launches the Flask server and automatically opens the browser.
Used by PyInstaller to create standalone executables.
"""

import sys
import os
import threading
import webbrowser
import socket

# When running as a PyInstaller bundle, set the correct base path
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
    os.chdir(BASE_DIR)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Add base dir to path so imports work
sys.path.insert(0, BASE_DIR)

from app import app

PORT = 8082


def find_free_port(start=8082, end=8099):
    """Find a free port in the given range."""
    for port in range(start, end):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.bind(('127.0.0.1', port))
            sock.close()
            return port
        except OSError:
            continue
    return start


def open_browser(port):
    """Open the default browser after a short delay."""
    import time
    time.sleep(1.5)
    webbrowser.open(f'http://localhost:{port}')


def main():
    port = find_free_port()
    print(f"Ghép Nhãn Vận Chuyển - Starting on http://localhost:{port}")
    print("Đóng cửa sổ này để tắt ứng dụng.")

    # Open browser in a separate thread
    browser_thread = threading.Thread(target=open_browser, args=(port,), daemon=True)
    browser_thread.start()

    # Run Flask (use_reloader=False is important for PyInstaller)
    app.run(host='127.0.0.1', port=port, use_reloader=False, debug=False)


if __name__ == '__main__':
    main()
