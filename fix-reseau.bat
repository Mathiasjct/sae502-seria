@echo off
set LOG=%USERPROFILE%\Documents\sae502-logs\fix-reseau.log
echo Mot de passe SSH puis sudo : root (2 fois)
ssh -t -p 2222 rt@127.0.0.1 "sudo systemctl restart dhcpcd; sleep 3; echo 'nameserver 1.1.1.1' | sudo tee /etc/resolv.conf; ping -c 2 -W 3 1.1.1.1; ping -c 2 -W 3 deb.debian.org" > "%LOG%" 2>&1
type "%LOG%"
pause
