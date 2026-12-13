@echo off
REM Updates the Power BI data files with the newest SMARD prices + solar/wind, then you click Refresh in Power BI
cd /d "%~dp0"
python python\smard_loader.py --update-csv
echo.
echo Finished. Now open Power BI and click Home - Refresh.
pause
