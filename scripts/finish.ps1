# Termine les étapes manuelles : redirection HTTPS, test de update.yml, push GitHub.
# Les mots de passe et l'authentification GitHub sont saisis par l'utilisateur.
$logDir = "$HOME\Documents\sae502-logs"
New-Item -ItemType Directory -Force $logDir | Out-Null
$log = "$logDir\finish-$(Get-Date -Format yyyyMMdd-HHmmss).log"
Start-Transcript -Path $log | Out-Null

Write-Host "== 1/4 Redirection VirtualBox 127.0.0.1:9443 -> 443 de la VM =="
$vbm = "C:\Program Files\Oracle\VirtualBox\VBoxManage.exe"
& $vbm controlvm "seria-debian" natpf1 "https,tcp,127.0.0.1,9443,,443"

Write-Host "== 2/4 Copie du projet dans la VM (mot de passe rt) =="
scp -P 2222 -r "$HOME\Documents\sae502-seria" rt@127.0.0.1:/home/rt/

Write-Host "== 3/4 Test de update.yml (rt, sudo, puis mot de passe Vault) =="
ssh -t -p 2222 rt@127.0.0.1 "cd ~/sae502-seria && ansible-playbook update.yml --ask-vault-pass --ask-become-pass"

Write-Host "== 4/4 Verification HTTPS depuis le PC =="
curl.exe -k -s -o NUL -w "HTTPS 9443 : code %{http_code}`n" https://127.0.0.1:9443/health

Stop-Transcript | Out-Null
Write-Host "Terminé. Journal : $log"
