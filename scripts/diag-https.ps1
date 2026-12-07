# Diagnostic de l'accès HTTPS depuis l'hôte (redirection VirtualBox 8443 -> 443).
# Saisir : mot de passe rt (SSH), puis mot de passe sudo.
$logDir = "$HOME\Documents\sae502-logs"
New-Item -ItemType Directory -Force $logDir | Out-Null
$log = "$logDir\diag-https-$(Get-Date -Format yyyyMMdd-HHmmss).log"
Start-Transcript -Path $log | Out-Null
ssh -t -p 2222 rt@127.0.0.1 "ip -4 -br addr; echo '--- test via 10.0.2.15 ---'; curl -k -s -o /dev/null -w 'via IP VM : %{http_code}\n' https://10.0.2.15/health; echo '--- ports ---'; sudo ss -ltnp | grep -E ':(80|443) '; echo '--- ufw ---'; sudo ufw status verbose; echo '--- iptables FORWARD ---'; sudo iptables -S FORWARD | head -20; echo '--- proxy ---'; sudo docker ps --format '{{.Names}} {{.Ports}}' | grep proxy"
curl.exe -k -v --max-time 8 https://127.0.0.1:8443/health 2>&1 | Select-Object -First 20
Stop-Transcript | Out-Null
