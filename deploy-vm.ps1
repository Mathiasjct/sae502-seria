# Copie le projet dans la VM seria-debian (NAT, SSH 127.0.0.1:2222) et lance le déploiement.
# Les mots de passe sont saisis par l'utilisateur ; la sortie est journalisée.
$logDir = "$HOME\Documents\sae502-logs"
New-Item -ItemType Directory -Force $logDir | Out-Null
$log = "$logDir\deploy-$(Get-Date -Format yyyyMMdd-HHmmss).log"
Start-Transcript -Path $log | Out-Null
scp -P 2222 -r "$HOME\Documents\sae502-seria" rt@127.0.0.1:/home/rt/
ssh -t -p 2222 rt@127.0.0.1 "bash ~/sae502-seria/scripts/vm-deploy.sh"
Stop-Transcript | Out-Null
Write-Host "Terminé. Journal : $log"
