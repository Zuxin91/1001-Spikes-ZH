@echo off
setlocal EnableExtensions

rem 1001 Spikes Simplified Chinese localization - uninstall helper
rem Place this repository inside the game folder, or drag the game folder onto
rem this file, or run: uninstall.bat "C:\path\to\1001 Spikes"

set "GAME=%~1"
if "%GAME%"=="" for %%I in ("%~dp0..") do if exist "%%~fI\1001 Spikes.exe" set "GAME=%%~fI"

if "%GAME%"=="" goto :not_found
if not exist "%GAME%\1001 Spikes.exe" goto :bad_game

if exist "%GAME%\dinput8.dll" del /Q "%GAME%\dinput8.dll"
if exist "%GAME%\Resources\zh" rmdir /S /Q "%GAME%\Resources\zh"

echo.
echo Removed dinput8.dll and Resources\zh from:
echo   "%GAME%"
echo.
echo To restore the original fonts, cutscenes and levels, open Steam:
echo   Library ^> 1001 Spikes ^> Properties ^> Installed Files ^> Verify integrity
echo.
echo The original 1001 Spikes.exe and steam_api.dll were never modified.
echo.
pause
exit /b 0

:not_found
echo.
echo Could not find the game directory automatically.
echo Drag the 1001 Spikes game folder (the folder containing 1001 Spikes.exe)
echo onto this uninstall.bat file, or run:
echo   uninstall.bat "C:\path\to\1001 Spikes"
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
