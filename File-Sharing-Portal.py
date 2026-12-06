import os
import socket
import sys
from urllib.parse import quote
from flask import Flask, render_template_string, send_from_directory, abort

app = Flask(__name__)

# Automatically creates and uses "AlNoor-Shared-Folder" next to the .exe (or script)
if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(os.path.abspath(sys.executable))
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SHARED_DIR = os.path.abspath(os.path.join(BASE_DIR, "AlNoor-Shared-Folder"))
os.makedirs(SHARED_DIR, exist_ok=True)

IGNORED_NAMES = {"desktop.ini", "thumbs.db", ".ds_store"}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Al-Noor Computer Skills Academy</title>
    <style>
        * { box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: #eef2f7;
            color: #1e293b;
            margin: 0;
            padding: 32px 16px;
        }
        .container {
            max-width: 820px;
            margin: auto;
            background: #ffffff;
            border-radius: 14px;
            box-shadow: 0 8px 24px rgba(15, 41, 74, 0.08);
            overflow: hidden;
            border: 1px solid #dbe4f0;
        }
        .header {
            background: linear-gradient(135deg, #0f294a 0%, #1e3a8a 100%);
            color: #ffffff;
            padding: 24px 30px;
        }
        .header h1 {
            margin: 0 0 6px 0;
            font-size: 24px;
            font-weight: 700;
            letter-spacing: 0.2px;
        }
        .header p {
            margin: 0;
            color: #dbeafe;
            font-size: 14px;
            line-height: 1.5;
        }
        .body {
            padding: 26px 30px;
        }
        .url-bar {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            gap: 10px;
            background: #f1f5f9;
            border: 1px solid #cbd5e1;
            padding: 10px 14px;
            border-radius: 10px;
        }
        .url-code {
            font-family: Consolas, Monaco, monospace;
            font-size: 15px;
            font-weight: 700;
            color: #0f294a;
            flex: 1;
            min-width: 190px;
        }
        .btn {
            background: #0f294a;
            color: #ffffff;
            border: none;
            padding: 8px 14px;
            border-radius: 7px;
            text-decoration: none;
            font-size: 13px;
            font-weight: 600;
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            gap: 6px;
            transition: background 0.15s ease;
        }
        .btn:hover { background: #1e3a8a; }
        .btn-download { background: #1d4ed8; padding: 7px 14px; }
        .btn-download:hover { background: #0f294a; }
        .meta-row {
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 10px;
            margin-top: 24px;
            padding-bottom: 12px;
            border-bottom: 2px solid #e2e8f0;
        }
        .meta-title {
            margin: 0;
            font-size: 17px;
            color: #0f294a;
            font-weight: 700;
        }
        .count-pill {
            background: #e0e7ff;
            color: #1e3a8a;
            font-size: 12px;
            font-weight: 700;
            padding: 4px 10px;
            border-radius: 999px;
        }
        .breadcrumb {
            margin-top: 12px;
            font-size: 13px;
            color: #475569;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .breadcrumb a {
            color: #1e3a8a;
            font-weight: 600;
            text-decoration: none;
        }
        .breadcrumb a:hover { text-decoration: underline; }
        ul {
            list-style: none;
            padding: 0;
            margin: 12px 0 0 0;
        }
        li {
            padding: 13px 14px;
            border-bottom: 1px solid #f1f5f9;
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 12px;
            border-radius: 8px;
        }
        li:hover { background: #f8fafc; }
        li:last-child { border-bottom: none; }
        .item-info {
            display: flex;
            flex-direction: column;
            min-width: 0;
        }
        .item-name {
            font-weight: 600;
            color: #0f172a;
            word-break: break-word;
        }
        .item-sub {
            font-size: 12px;
            color: #64748b;
            margin-top: 2px;
        }
        .folder-link {
            color: #0f294a;
            font-weight: 700;
            text-decoration: none;
        }
        .folder-link:hover { text-decoration: underline; }
        .empty {
            color: #64748b;
            background: #f8fafc;
            border: 1px dashed #cbd5e1;
            border-radius: 10px;
            text-align: center;
            padding: 28px 20px;
            margin-top: 14px;
            font-size: 14px;
        }
        .footer-note {
            margin-top: 20px;
            font-size: 12px;
            color: #64748b;
        }
        .footer-note code {
            background: #f1f5f9;
            padding: 2px 6px;
            border-radius: 4px;
            color: #0f294a;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Al-Noor Computer Skills Academy</h1>
            <p>Local Class File Sharing Portal &mdash; Connect to the academy Wi-Fi and open the address below in any browser.</p>
        </div>
        <div class="body">
            <div class="url-bar">
                <span class="url-code" id="portalUrl">http://{{ local_ip }}:5000</span>
                <button class="btn" type="button" onclick="copyPortalUrl()">Copy Link</button>
            </div>

            <div class="meta-row">
                <h2 class="meta-title">Available Class Materials</h2>
                <span class="count-pill">{{ folders|length }} folder(s) &bull; {{ files|length }} file(s)</span>
            </div>

            {% if subpath %}
            <div class="breadcrumb">
                <span>Folder: <strong>{{ subpath }}</strong></span>
                <span>&bull;</span>
                <a href="{{ parent_url }}">&larr; Back</a>
                <a href="/">Root</a>
            </div>
            {% endif %}

            {% if folders or files %}
            <ul>
                {% for folder in folders %}
                <li>
                    <div class="item-info">
                        <a class="folder-link" href="{{ folder.url }}">📁 {{ folder.name }}</a>
                        <span class="item-sub">Folder</span>
                    </div>
                    <a class="btn" href="{{ folder.url }}">Open</a>
                </li>
                {% endfor %}

                {% for file in files %}
                <li>
                    <div class="item-info">
                        <span class="item-name">📄 {{ file.name }}</span>
                        <span class="item-sub">{{ file.size }}</span>
                    </div>
                    <a class="btn btn-download" href="{{ file.url }}" download>Download</a>
                </li>
                {% endfor %}
            </ul>
            {% else %}
            <div class="empty">
                No files found here yet. Drop files into the <strong>"AlNoor-Shared-Folder"</strong> folder next to the app.
            </div>
            {% endif %}

            <div class="footer-note">
                Shared directory: <code>{{ shared_dir }}</code>
            </div>
        </div>
    </div>

    <script>
        function copyPortalUrl() {
            const urlText = document.getElementById("portalUrl").innerText;
            if (navigator.clipboard && navigator.clipboard.writeText) {
                navigator.clipboard.writeText(urlText).catch(() => fallbackCopy(urlText));
            } else {
                fallbackCopy(urlText);
            }
        }
        function fallbackCopy(text) {
            const temp = document.createElement("textarea");
            temp.value = text;
            document.body.appendChild(temp);
            temp.select();
            document.execCommand("copy");
            document.body.removeChild(temp);
        }
    </script>
</body>
</html>
"""


def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        ip = s.getsockname()[0]
    except Exception:
        ip = "127.0.0.1"
    finally:
        s.close()
    return ip


def format_size(num_bytes):
    units = ["B", "KB", "MB", "GB"]
    size = float(num_bytes)
    for unit in units:
        if size < 1024 or unit == units[-1]:
            return f"{size:.0f} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024


def is_ignored(name):
    lower = name.lower()
    return name.startswith("~$") or lower in IGNORED_NAMES


def resolve_safe_path(rel_path=""):
    clean_rel = rel_path.strip("/\\")
    target = os.path.abspath(os.path.join(SHARED_DIR, clean_rel))
    if target != SHARED_DIR and not target.startswith(SHARED_DIR + os.sep):
        abort(403)
    return clean_rel, target


@app.route("/")
@app.route("/browse/")
@app.route("/browse/<path:subpath>")
def browse(subpath=""):
    os.makedirs(SHARED_DIR, exist_ok=True)
    clean_rel, target_dir = resolve_safe_path(subpath)

    if not os.path.exists(target_dir) or not os.path.isdir(target_dir):
        abort(404)

    folders = []
    files = []

    for entry in sorted(os.listdir(target_dir), key=str.lower):
        if is_ignored(entry):
            continue
        full_path = os.path.join(target_dir, entry)
        rel_item = f"{clean_rel}/{entry}" if clean_rel else entry
        encoded_rel = quote(rel_item)

        if os.path.isdir(full_path):
            folders.append({
                "name": entry,
                "url": f"/browse/{encoded_rel}"
            })
        elif os.path.isfile(full_path):
            files.append({
                "name": entry,
                "size": format_size(os.path.getsize(full_path)),
                "url": f"/download/{encoded_rel}"
            })

    parent_rel = "/".join(clean_rel.split("/")[:-1]) if clean_rel else ""
    parent_url = f"/browse/{quote(parent_rel)}" if parent_rel else "/"

    return render_template_string(
        HTML_TEMPLATE,
        folders=folders,
        files=files,
        subpath=clean_rel,
        parent_url=parent_url,
        local_ip=get_local_ip(),
        shared_dir=SHARED_DIR
    )


@app.route("/download/<path:filename>")
def download(filename):
    os.makedirs(SHARED_DIR, exist_ok=True)
    clean_rel, target_file = resolve_safe_path(filename)
    parent_dir = os.path.dirname(target_file)
    base_name = os.path.basename(target_file)

    if not os.path.isfile(target_file):
        abort(404)

    return send_from_directory(parent_dir, base_name, as_attachment=True)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
