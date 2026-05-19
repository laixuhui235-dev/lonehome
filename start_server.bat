@echo off
cd /d D:\dxClaude
echo 宿舍电费查询 - 手机访问
echo ============================
echo.
REM 获取本机局域网IP
for /f "tokens=2 delims=:" %%i in ('ipconfig ^| findstr /i "IPv4"') do set ip=%%i
set ip=%ip: =%
echo 手机打开浏览器访问：
echo.
echo   http://%ip%:5000
echo.
echo 按 Ctrl+C 停止服务器
echo ============================
echo.
python app.py
pause
