@echo off
title Little Kingdom Chess - recording the v1.5 voices
cd /d "%~dp0"
echo.
echo  Little Kingdom Chess v1.5 voices
echo  --------------------------------
echo  This adds the 78 new lines, records them with your graphics card,
echo  and puts them into the game. Leave this window open until it says Finished.
echo.
if not exist ".venv\Scripts\python.exe" (
  echo  STOPPED: the voice model is not set up in this folder.
  echo  These files must go in the same folder as run-me.bat, gen.py and embed.py.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" add-v1.5-lines.py
if errorlevel 1 (
  echo  Nothing was recorded. Fix the problem above, then double-click this file again.
  pause
  exit /b 1
)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup.ps1"
echo.
echo  Finished. You can close this window.
pause
