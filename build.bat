@echo off
REM MelloPet build script
REM 需要: conda 环境 "mellopet-build" (Python 3.12 + PySide6 + PyInstaller)

echo Killing any running MelloPet processes...
taskkill /f /im MelloPet.exe 2>nul
timeout /t 1 /nobreak >nul

echo Cleaning old builds...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

echo Building MelloPet...
call conda run -n mellopet-build pyinstaller MelloPet.spec --distpath dist --workpath build --noconfirm

echo.
echo Build complete. Exe location: dist\MelloPet\MelloPet.exe
