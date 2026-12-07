@echo off
setlocal
cd /d "%~dp0" || goto fail
if not exist "main.py" goto fail
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" -c "import sys; assert sys.version_info >= (3,11); import PySide6.QtWidgets; import sudachipy; import sudachidict_core" >nul 2>&1
    if not errorlevel 1 goto venv
)
where python >nul 2>&1
if not errorlevel 1 (
    python -c "import sys; assert sys.version_info >= (3,11); import PySide6.QtWidgets; import sudachipy; import sudachidict_core" >nul 2>&1
    if not errorlevel 1 goto system
)
where py >nul 2>&1
if not errorlevel 1 (
    py -3 -c "import sys; assert sys.version_info >= (3,11); import PySide6.QtWidgets; import sudachipy; import sudachidict_core" >nul 2>&1
    if not errorlevel 1 goto launcher
)
echo No usable Python environment found.
echo Run setup.bat or python -m pip install -r requirements.txt
goto fail
:venv
echo Starting with virtual environment...
".venv\Scripts\python.exe" main.py
goto result
:system
echo Starting with system Python...
python main.py
goto result
:launcher
echo Starting with Python launcher...
py -3 main.py
:result
if errorlevel 1 goto fail
exit /b 0
:fail
echo Startup failed. See the messages above.
pause
exit /b 1
