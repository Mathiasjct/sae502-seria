# Demonstration complete depuis l'hote : la VM recupere le projet sur GitHub (comme une machine neuve),
# puis deroule les 6 etapes. Mots de passe a saisir : SSH, sudo (git), Vault, sudo, base de donnees.
$logDir = "$HOME\Documents\sae502-logs"
New-Item -ItemType Directory -Force $logDir | Out-Null
$log = "$logDir\demo-$(Get-Date -Format yyyyMMdd-HHmmss).log"
Start-Transcript -Path $log | Out-Null
$depot = "https://github.com/Mathiasjct/sae502-seria.git"
$cmd = "command -v git >/dev/null || { echo 'Installation de git'; sudo apt-get update -qq && sudo apt-get install -y git; }; " +
       "rm -rf ~/sae502-seria && git clone $depot ~/sae502-seria && bash ~/sae502-seria/scripts/vm-demo.sh"
ssh -t -p 2222 rt@127.0.0.1 $cmd
curl.exe -k -s https://127.0.0.1:9443/health
Stop-Transcript | Out-Null
Write-Host "`nTermine. Journal : $log"
