@echo off
title Little Kingdom Chess - update to v1.6
cd /d "%~dp0"
echo.
echo  Little Kingdom Chess: adding "Jump anywhere" (v1.6)
echo  ---------------------------------------------------
echo  This updates your v1.5 game file. Your recorded voices stay in it.
echo.
set "PY="
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"
if not defined PY (where py >nul 2>nul && set "PY=py")
if not defined PY (where python >nul 2>nul && set "PY=python")
if not defined PY (
  echo  STOPPED: Python was not found. Put this file in your LKC-voices folder
  echo  next to run-me.bat, then double-click it again.
  pause
  exit /b 1
)
"%PY%" make-v1.6.py
echo.
echo  Finished. You can close this window.
pause
