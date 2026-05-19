import requests
import sys
import io
from datetime import datetime
import ctypes

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

WARN_THRESHOLD = 10  # 低于此值弹窗提醒

url = "http://221.7.150.22:10005/v1/cgElec/elec/query"
data = {"room_id": "H4514"}

r = requests.post(url, data=data)
res = r.json()

if res.get("retCode") == 200:
    d = res["data"]
    balance = float(d["balance"])
    room = d["room_name"]
    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    msg = f"[{now}] {room} 电费余额：{balance} 元"
    print(msg)

    with open("elec_log.txt", "a", encoding="utf-8") as f:
        f.write(msg + "\n")

    if balance < WARN_THRESHOLD:
        warn = f"宿舍电费低于 {WARN_THRESHOLD} 元！\n当前余额：{balance} 元\n请及时充值！"
        ctypes.windll.user32.MessageBoxW(0, warn, "电费不足提醒", 0x30 | 0x1)
    else:
        print("余额充足")
else:
    error_msg = f"查询失败: {res}"
    print(error_msg)
    ctypes.windll.user32.MessageBoxW(0, f"查询电费失败，请检查网络\n{error_msg}", "查询失败", 0x10)
