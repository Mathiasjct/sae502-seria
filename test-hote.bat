@echo off
set LOG=%USERPROFILE%\Documents\sae502-logs\test-hote.log
(ping -n 2 1.1.1.1 & ping -n 2 deb.debian.org & ipconfig | findstr /i "IPv4 passerelle") > "%LOG%" 2>&1
type "%LOG%"
pause
