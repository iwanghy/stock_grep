@echo off
echo 启动股票看板前端服务...
cd /d %~dp0
streamlit run app.py
pause

