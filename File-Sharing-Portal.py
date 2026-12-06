import os
import socket
from flask import Flask, render_template_string, send_from_directory

app = Flask(__name__)

# Automatically looks for a folder named "AlNoor_Shared_Files" right next to the .exe
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SHARED_DIR = os.path.join(BASE_DIR, "AlNoor_Shared_Files")
os.makedirs(SHARED_DIR, exist_ok=True)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Al-Noor Computer Skills Academy</title>
    <style>
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #f0f4f8; color: #333; margin: 0; padding: 40px; }
        .container { max-width: 800px; margin: auto; background: white; padding: 30px; border-radius: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.05); }
        h1 { color: #1e3a8a; margin-top: 0; font-size: 24px; }
        .badge { background: #e0e7ff; color: #3730a3; padding: 6px 12px; border-radius: 6px; font-weight: bold; font-family: monospace; font-size: 16px; display: inline-block; margin-top: 10px; }
        ul { list-style: none; padding: 0; margin-top: 20px; }
        li { padding: 14px 16px; border-bottom: 1px solid #f1f5f9; display: flex; justify-content: space-between; align-items: center; }
        li:last-child { border-bottom: none; }
        a { background: #2563eb; color: white; padding: 8px 16px; border-radius: 6px; text-decoration: none; font-size: 14px; font-weight: 500; }
        a:hover { background: #1d4ed8; }
        .empty { color: #94a3b8; font-style: italic; text-align: center; padding: 30px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Al-Noor Computer Skills Academy</h1>
        <p>Local Network File Sharing Portal. Connect to the academy Wi-Fi and open this address in your browser:</p>
        <div class="badge">http://{{ local_ip }}:5000</div>
        
        <h3 style="margin-top: 30px; color: #475569;">📂 Available Class Materials</h3>
        <ul>
            {% if files %}
                {% for f in files %}
                <li>
                    <span>{{ f }}</span>
                    <a href="/download/{{ f }}" download>Download</a>
                </li>
                {% endfor %}
            {% else %}
                <div class="empty">No files found. Drop files into the "AlNoor_Shared_Files" folder next to the app.</div>
            {% endif %}
        </ul>
    </div>
</body>
</html>
"""

def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        IP = s.getsockname()[0]
    except Exception:
        IP = "127.0.0.1"
    finally:
        s.close()
    return IP

@app.route("/")
def index():
    files = os.listdir(SHARED_DIR) if os.path.exists(SHARED_DIR) else []
    return render_template_string(HTML_TEMPLATE, files=files, local_ip=get_local_ip())

@app.route("/download/<path:filename>")
def download(filename):
    return send_from_directory(SHARED_DIR, filename, as_attachment=True)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
