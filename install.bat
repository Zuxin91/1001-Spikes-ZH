@echo off
setlocal EnableExtensions

rem 1001 Spikes Simplified Chinese localization - installer
rem Place this repository inside the game folder, or drag the game folder onto
rem this file, or run: install.bat "C:\path\to\1001 Spikes"

set "PATCH=%~dp0"
set "GAME=%~1"

if "%GAME%"=="" for %%I in ("%~dp0..") do if exist "%%~fI\1001 Spikes.exe" set "GAME=%%~fI"

if "%GAME%"=="" goto :not_found
if not exist "%GAME%\1001 Spikes.exe" goto :bad_game

echo Installing 1001 Spikes Simplified Chinese localization...
echo Game folder: "%GAME%"

xcopy /E /I /Y /R "%PATCH%overlay\*" "%GAME%\" >nul
if errorlevel 1 goto :copy_failed

echo.
echo Done. Launch 1001 Spikes from Steam.
echo Do NOT use "Verify integrity of game files" after installation.
echo If Steam overwrites the files, run this installer again.
echo.
pause
exit /b 0

:not_found
echo.
echo Could not find the game directory automatically.
echo Drag the 1001 Spikes game folder (the folder containing 1001 Spikes.exe)
echo onto this install.bat file, or run:
echo   install.bat "C:\path\to\1001 Spikes"
echo.
pause
exit /b 1

:bad_game
echo.
echo Invalid game directory: "%GAME%"
echo That folder does not contain 1001 Spikes.exe.
echo.
pause
exit /b 1

:copy_failed
echo.
echo Copy failed. Close the game, check write permissions, or run as administrator.
echo.
pause
exit /b 1
