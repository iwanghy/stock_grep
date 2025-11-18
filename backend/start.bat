@echo off
echo 启动股票看板后端服务...
cd /d %~dp0
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
pause

