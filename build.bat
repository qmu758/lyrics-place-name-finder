@echo off
cd /d "%~dp0"
.venv\Scripts\python.exe -m PyInstaller --noconfirm --onedir --name LyricsPlaceNameFinder --collect-all sudachipy --collect-all sudachidict_core --add-data "data;data" main.py
if errorlevel 1 goto fail
exit /b 0
:fail
echo Operation failed. See the error above.
pause
exit /b 1
