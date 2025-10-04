@echo off
echo ========================================
echo Drone Mission Control System
echo ========================================
echo.
echo Installing dependencies...
pip install opencv-python numpy
echo.
echo Starting Drone Mission Control...
echo.
python drone_detection.py
pause
