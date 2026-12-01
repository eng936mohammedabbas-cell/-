@echo off
title Fe3O4@SiO2-HA Modern Simulator v3
echo ========================================================
echo   جاري تشغيل الواجهة العصرية المحدثة...
echo ========================================================
pip install -r requirements.txt
start "" pythonw gui_app.py
if errorlevel 1 python gui_app.py
