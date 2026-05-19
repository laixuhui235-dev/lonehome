import subprocess, threading, time, sys, socket

def start_flask():
    try:
        from app import app
        app.run(host="0.0.0.0", port=5000, debug=False)
    except Exception as e:
        print(f"[Flask 错误] {e}")

def port_open(port):
    s = socket.socket()
    try:
        s.connect(("127.0.0.1", port))
        s.close()
        return True
    except:
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("  宿舍电费查询")
    print("=" * 50)

    # 启动 Flask
    t = threading.Thread(target=start_flask, daemon=True)
    t.start()
    time.sleep(3)

    if not port_open(5000):
        print("[失败] Flask 未能在端口 5000 上启动")
        print("[诊断] 尝试手动测试：在命令行运行 python app.py，看报什么错")
        input("\n按回车退出...")
        sys.exit(1)
    print("[OK] Flask 已在端口 5000 运行")

    # 启动 SSH 隧道
    try:
        proc = subprocess.Popen(
            ["ssh", "-o", "StrictHostKeyChecking=no",
                   "-o", "ServerAliveInterval=30",
                   "-R", "80:localhost:5000",
                   "nokey@localhost.run"],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            bufsize=0
        )
    except FileNotFoundError:
        print("[失败] 找不到 ssh 命令")
        print("[解决] 确保 Git Bash 已安装（ssh 在 C:\\Program Files\\Git\\usr\\bin\\ssh.exe）")
        input("\n按回车退出...")
        sys.exit(1)

    print("[OK] 正在连接隧道服务器...\n")
    for line in iter(proc.stdout.readline, b""):
        try:
            text = line.decode("utf-8", errors="replace").strip()
        except:
            continue
        if text:
            print(text)
            if "lhr.life" in text and "https://" in text:
                url = text.split("https://")[-1].split()[0]
                print(f"\n{'=' * 50}")
                print(f"  手机打开: https://{url}")
                print(f"{'=' * 50}\n")

    proc.wait()
