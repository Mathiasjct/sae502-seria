# Démonstration complète depuis l'hôte : copie, puis déroulé dans la VM (4 mots de passe à saisir).
$logDir = "$HOME\Documents\sae502-logs"
New-Item -ItemType Directory -Force $logDir | Out-Null
$log = "$logDir\demo-$(Get-Date -Format yyyyMMdd-HHmmss).log"
Start-Transcript -Path $log | Out-Null
# On copie les dossiers utiles (sans .git, dont les objets sont en lecture seule dans la VM).
Set-Location "$HOME\Documents\sae502-seria"
ssh -p 2222 rt@127.0.0.1 "mkdir -p ~/sae502-seria"
scp -P 2222 -r roles inventory playbooks scripts docs site.yml update.yml requirements.yml ansible.cfg README.md rt@127.0.0.1:/home/rt/sae502-seria/
ssh -t -p 2222 rt@127.0.0.1 "bash ~/sae502-seria/scripts/vm-demo.sh"
curl.exe -k -s https://127.0.0.1:9443/health
Stop-Transcript | Out-Null
Write-Host "`nTerminé. Journal : $log"
