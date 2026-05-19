from flask import Flask, render_template_string
import requests
from datetime import datetime
import threading
import time
import platform
import ctypes
import sys

app = Flask(__name__)

API_URL = "http://221.7.150.22:10005/v1/cgElec/elec/query"
ROOM_ID = "H4514"
WARN = 10
ALERTED = False

HTML = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>宿舍电费</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:-apple-system,sans-serif;background:#f0f2f5;display:flex;justify-content:center;align-items:center;min-height:100vh;padding:20px}
.card{background:#fff;border-radius:16px;padding:32px 24px;width:100%;max-width:360px;box-shadow:0 2px 12px rgba(0,0,0,.08);text-align:center}
.room{font-size:14px;color:#666;margin-bottom:4px}
.balance{font-size:56px;font-weight:700;color:#1a1a1a;margin:16px 0 4px}
.unit{font-size:16px;color:#666;margin-bottom:20px}
.label{display:inline-block;padding:4px 12px;border-radius:20px;font-size:13px;font-weight:500;margin-bottom:24px}
.ok{background:#e8f5e9;color:#2e7d32}
.warn{background:#fbe9e7;color:#c62828}
.btn{display:block;width:100%;padding:14px;border:none;border-radius:12px;font-size:16px;font-weight:600;cursor:pointer;background:#1976d2;color:#fff}
.btn:active{background:#1565c0}
.time{font-size:12px;color:#999;margin-top:16px}
</style>
</head>
<body>
<div class="card">
  <div class="room">{{room}}</div>
  <div class="balance">{{balance}}</div>
  <div class="unit">元</div>
  <div class="label {{cls}}">{{text}}</div>
  <button class="btn" onclick="location.reload()">刷新</button>
  <div class="time">更新于 {{time}}</div>
</div>
</body>
</html>"""

def popup_alert(b):
    if platform.system() == "Windows":
        ctypes.windll.user32.MessageBoxW(
            0, f"宿舍电费低于 {WARN} 元！\n当前余额：{b} 元",
            "电费不足提醒", 0x30 | 0x1)
    else:
        print(f"[ALERT] 余额不足：{b} 元")

def check_balance():
    global ALERTED
    try:
        r = requests.post(API_URL, data={"room_id": ROOM_ID}, timeout=5)
        res = r.json()
        if res.get("retCode") == 200:
            b = float(res["data"]["balance"])
            if b < WARN and not ALERTED:
                popup_alert(b)
                ALERTED = True
            elif b >= WARN:
                ALERTED = False
    except:
        pass

def bg_check():
    while True:
        time.sleep(3600)
        check_balance()

threading.Thread(target=bg_check, daemon=True).start()

@app.route("/")
def index():
    check_balance()
    try:
        r = requests.post(API_URL, data={"room_id": ROOM_ID}, timeout=5)
        res = r.json()
        if res.get("retCode") == 200:
            d = res["data"]
            b = float(d["balance"])
            now = datetime.now().strftime("%m/%d %H:%M")
            warn = b < WARN
            return render_template_string(HTML,
                room=d["room_name"], balance=f"{b:.2f}",
                cls="warn" if warn else "ok",
                text="余额不足！请充值" if warn else "余额充足",
                time=now)
    except Exception:
        pass
    return render_template_string(HTML,
        room="查询失败", balance="--", cls="warn", text="请检查网络", time="")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
