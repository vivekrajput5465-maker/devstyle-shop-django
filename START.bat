@echo off
cd /d "%~dp0"
python -c "import django" >nul 2>&1
if errorlevel 1 (
    echo Django is missing. Run: python -m pip install -r requirements.txt
    pause
    exit /b 1
)
python manage.py migrate
if errorlevel 1 goto failed
python manage.py seed_demo
if errorlevel 1 goto failed
echo.
echo Open http://127.0.0.1:8000/ in your browser.
echo Press Ctrl+C to stop the server.
python manage.py runserver 127.0.0.1:8000
exit /b %errorlevel%
:failed
echo Setup failed. Read the error above.
pause
exit /b 1
