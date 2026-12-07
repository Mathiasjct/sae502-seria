# Diagnostic réseau de la VM (apt, DNS, route). Saisir : mot de passe rt, puis sudo.
$logDir = "$HOME\Documents\sae502-logs"
New-Item -ItemType Directory -Force $logDir | Out-Null
$log = "$logDir\diag-apt-$(Get-Date -Format yyyyMMdd-HHmmss).log"
Start-Transcript -Path $log | Out-Null
ssh -t -p 2222 rt@127.0.0.1 "date; echo '--- resolv ---'; cat /etc/resolv.conf; echo '--- route ---'; ip route; echo '--- ping ---'; ping -c 2 -W 3 1.1.1.1; ping -c 2 -W 3 deb.debian.org; echo '--- apt update ---'; sudo apt-get update 2>&1 | tail -15"
Stop-Transcript | Out-Null
