@echo off
echo ==================================
echo Chat App - Installation Script
echo ==================================
echo.

REM Check Python
echo Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python not found. Please install Python 3.8+
    pause
    exit /b 1
)
echo [OK] Python found

REM Check pip
echo Checking pip installation...
pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] pip not found. Please install pip
    pause
    exit /b 1
)
echo [OK] pip found

REM Create directories
echo Creating directory structure...
if not exist "models" mkdir models
if not exist "routes" mkdir routes
if not exist "static\css" mkdir static\css
if not exist "static\js" mkdir static\js
if not exist "static\images" mkdir static\images
if not exist "static\uploads" mkdir static\uploads
if not exist "templates" mkdir templates
echo [OK] Directories created

REM Create __init__.py files
echo Creating package files...
type nul > models\__init__.py
type nul > routes\__init__.py
echo [OK] Package files created

REM Create virtual environment
echo Creating virtual environment...
python -m venv venv
echo [OK] Virtual environment created

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
echo [OK] Virtual environment activated

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt
echo [OK] Dependencies installed

REM Check for default avatar
echo Checking for default avatar...
if not exist "static\images\default-avatar.png" (
    echo [WARNING] default-avatar.png not found
    echo   Please add a PNG image to static\images\default-avatar.png
) else (
    echo [OK] Default avatar found
)

echo.
echo ==================================
echo Installation Complete!
echo ==================================
echo.
echo Next steps:
echo 1. Activate virtual environment: venv\Scripts\activate
echo 2. Add default-avatar.png to static\images\ (if not done)
echo 3. Run the app: python app.py
echo 4. Open http://localhost:5000
echo.
echo Happy coding! 🚀
pause