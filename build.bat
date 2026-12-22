@echo off
rem Builds VowLauncher.exe with the Vow compiler: VOW_EXE, the vow-lang folder
rem next to this one, or vow on the PATH.
setlocal
cd /d "%~dp0"
set "VOW=%VOW_EXE%"
if not defined VOW if exist "..\vow-lang\vow.exe" set "VOW=..\vow-lang\vow.exe"
if not defined VOW if exist "..\vow-lang\target\release\vow.exe" set "VOW=..\vow-lang\target\release\vow.exe"
if not defined VOW set "VOW=vow"
"%VOW%" --window build launcher/main.vow -o VowLauncher.exe
if errorlevel 1 (
    echo.
    echo Could not build. See README.md.
    pause
    exit /b 1
)
