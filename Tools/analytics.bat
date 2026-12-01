@echo off
rem Double-click to see the play stats: it runs Tools/analytics_report.py --open, which reads the relay
rem with the key in Local/stats.json, prints the report here and opens it as a page, Local/analytics.html.
rem Windows only. Any arguments go to the script, e.g. analytics.bat --since 2026-11-20 or --test.
cd /d "%~dp0.."
if not exist "Local\stats.json" (
    echo Needs Local\stats.json with the relay's stats key: see Docs\stats.example.json.
    goto failed
)
set PYTHONIOENCODING=utf-8
set PY=python
where python >nul 2>nul || set PY=py -3
%PY% Tools\analytics_report.py --open %* || goto failed
exit /b 0

:failed
echo.
echo The report failed: see above.
pause
exit /b 1
