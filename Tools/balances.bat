@echo off
rem Double-click to see what is left on every API we pay for (T130): it runs Tools/balances.py,
rem which prints a table here and opens Local/balances.html in the browser. Windows only.
rem Any arguments go to the script, e.g. balances.bat --self-test.
cd /d "%~dp0.."
where python >nul 2>nul
if %errorlevel%==0 (
    python Tools\balances.py --open %*
) else (
    py -3 Tools\balances.py --open %*
)
if errorlevel 1 (
    echo.
    echo Something failed: see above.
    pause
)
