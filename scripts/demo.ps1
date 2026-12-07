# Démonstration complète depuis l'hôte : copie, puis déroulé dans la VM (4 mots de passe à saisir).
$logDir = "$HOME\Documents\sae502-logs"
New-Item -ItemType Directory -Force $logDir | Out-Null
$log = "$logDir\demo-$(Get-Date -Format yyyyMMdd-HHmmss).log"
Start-Transcript -Path $log | Out-Null
scp -P 2222 -r "$HOME\Documents\sae502-seria" rt@127.0.0.1:/home/rt/
ssh -t -p 2222 rt@127.0.0.1 "bash ~/sae502-seria/scripts/vm-demo.sh"
curl.exe -k -s https://127.0.0.1:9443/health
Stop-Transcript | Out-Null
Write-Host "`nTerminé. Journal : $log"
