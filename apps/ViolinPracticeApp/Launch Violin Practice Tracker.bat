@echo off
set "PYTHONW=%LOCALAPPDATA%\Programs\Python\Python314\pythonw.exe"
if not exist "%PYTHONW%" (
    echo Python 3.14 was not found at "%PYTHONW%".
    pause
    exit /b 1
)
start "" "%PYTHONW%" "%~dp0Practice Tracker.pyw"
