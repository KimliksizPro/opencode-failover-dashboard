@echo off
setlocal
set "DASHDIR=%~dp0"
set "DASHBOARD_PY=%DASHDIR%opencode_dashboard.py"

rem pythonw.exe: once PATH, yoksa kullanici kurulumu
set "PYTHONW="
for %%P in (pythonw.exe) do if not "%%~$PATH:P"=="" set "PYTHONW=%%~$PATH:P"
if not defined PYTHONW if exist "%LOCALAPPDATA%\Programs\Python\Python313\pythonw.exe" set "PYTHONW=%LOCALAPPDATA%\Programs\Python\Python313\pythonw.exe"

set "OPENCODE=%LOCALAPPDATA%\Programs\ai.opencode.desktop\OpenCode.exe"

rem Dashboard zaten calisiyorsa yeniden baslatma
netstat -ano 2>nul | findstr /R /C:":8089 .*LISTENING" >nul
if errorlevel 1 (
    if defined PYTHONW (
        if exist "%DASHBOARD_PY%" start /B "" "%PYTHONW%" "%DASHBOARD_PY%" --lan
    )
)

rem OpenCode'u ac
if exist "%OPENCODE%" start "" "%OPENCODE%"
endlocal
