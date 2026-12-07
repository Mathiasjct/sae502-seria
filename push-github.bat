@echo off
cd /d "%USERPROFILE%\Documents\sae502-seria"
git push --force origin main > "%USERPROFILE%\Documents\sae502-logs\push-github.log" 2>&1
type "%USERPROFILE%\Documents\sae502-logs\push-github.log"
echo.
pause
