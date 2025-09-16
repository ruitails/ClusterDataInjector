@echo off
setlocal enabledelayedexpansion

REM ClusterDataInjector - Windows Build Script
REM Equivalent to Makefile for Windows users

if "%1"=="" goto :help
if "%1"=="help" goto :help
if "%1"=="install" goto :install
if "%1"=="install-dev" goto :install-dev
if "%1"=="run" goto :run
if "%1"=="build" goto :build
if "%1"=="clean" goto :clean
if "%1"=="lint" goto :lint
if "%1"=="format" goto :format
if "%1"=="test" goto :test
if "%1"=="build-win" goto :build-win
goto :help

:help
echo Available commands:
echo.
echo   install      Install the package
echo   install-dev  Install development dependencies
echo   run          Run the application
echo   build        Build the package
echo   clean        Clean build artifacts
echo   lint         Run linting
echo   format       Format code
echo   test         Run tests (placeholder)
echo   build-win    Build executable on Windows
echo.
echo Usage: make.bat [command]
echo.
goto :end

:install
echo Installing package...
pip install -e .
if %errorlevel% neq 0 (
    echo Error: Installation failed
    exit /b 1
)
echo Package installed successfully!
goto :end

:install-dev
echo Installing development dependencies...
pip install -e ".[dev]"
if %errorlevel% neq 0 (
    echo Error: Development installation failed
    exit /b 1
)
echo Development dependencies installed successfully!
goto :end

:run
echo Running application...
python -m cluster_data_injector
goto :end

:build
echo Building package...
python -m build
if %errorlevel% neq 0 (
    echo Error: Build failed
    exit /b 1
)
echo Package built successfully!
goto :end

:clean
echo Cleaning build artifacts...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist *.egg-info rmdir /s /q *.egg-info
for /d /r . %%d in (__pycache__) do @if exist "%%d" rmdir /s /q "%%d"
for /r . %%f in (*.pyc) do @if exist "%%f" del "%%f"
echo Clean completed!
goto :end

:lint
echo Running linting...
ruff check cluster_data_injector/
if %errorlevel% neq 0 (
    echo Error: Ruff linting failed
    exit /b 1
)
mypy cluster_data_injector/
if %errorlevel% neq 0 (
    echo Error: MyPy type checking failed
    exit /b 1
)
echo Linting completed successfully!
goto :end

:format
echo Formatting code...
black cluster_data_injector/
if %errorlevel% neq 0 (
    echo Error: Black formatting failed
    exit /b 1
)
ruff check --fix cluster_data_injector/
if %errorlevel% neq 0 (
    echo Error: Ruff auto-fix failed
    exit /b 1
)
echo Code formatting completed!
goto :end

:test
echo No tests configured yet
goto :end

:build-win
echo Building Windows executable...
if not exist resources\icon.ico (
    echo Warning: resources\icon.ico not found, using default icon
)
python -m PyInstaller --noconfirm --onefile --windowed ^
    --name ClusterDataInjector ^
    --icon resources\icon.ico ^
    --add-data "config;config" ^
    --add-data "resources;resources" ^
    --add-data "cluster_data_injector;cluster_data_injector" ^
    --distpath . ^
    cluster_data_injector\main.py
if %errorlevel% neq 0 (
    echo Error: Executable build failed
    exit /b 1
)
echo Windows executable built successfully!
echo Executable location: ClusterDataInjector.exe
goto :end

:end
endlocal
