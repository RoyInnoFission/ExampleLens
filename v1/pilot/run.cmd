@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "PYTHONUTF8=1"
if exist ".venv\Scripts\python.exe" (
    set "EXAMPLE_PY=.venv\Scripts\python.exe"
    goto run
)
set "SELECTED=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\selected-framework"
if exist "%SELECTED%" set /p "FRAMEWORK="<"%SELECTED%"
if defined FRAMEWORK if exist "%FRAMEWORK%\dependencies\python\python.exe" (
    set "EXAMPLE_PY=%FRAMEWORK%\dependencies\python\python.exe"
    goto run
)
where py.exe >nul 2>nul
if not errorlevel 1 (
    set "EXAMPLE_PY=py.exe"
    goto run
)
set "EXAMPLE_PY=python.exe"
:run
"%EXAMPLE_PY%" -B option_examples.py --test || exit /b 1
"%EXAMPLE_PY%" -B pilot.py
exit /b %errorlevel%
