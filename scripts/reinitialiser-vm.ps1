# Remet la VM seria-debian en « machine neuve », prend l'instantané « VM-neuve », puis la redémarre.
# 2 mots de passe à saisir : SSH (utilisateur rt) puis sudo.
$logDir = "$HOME\Documents\sae502-logs"
New-Item -ItemType Directory -Force $logDir | Out-Null
Start-Transcript -Path "$logDir\reinit-$(Get-Date -Format yyyyMMdd-HHmmss).log" | Out-Null
$vb = "C:\Program Files\Oracle\VirtualBox\VBoxManage.exe"
$script = "$HOME\Documents\sae502-seria\scripts\vm-reset-neuve.sh"
$b64 = [Convert]::ToBase64String([IO.File]::ReadAllBytes($script))
ssh -t -p 2222 rt@127.0.0.1 "echo $b64 | base64 -d > /tmp/vm-reset-neuve.sh; bash /tmp/vm-reset-neuve.sh"
Write-Host "Attente de l'arrêt de la VM..."
for ($i = 0; $i -lt 60; $i++) {
  $etat = & $vb showvminfo seria-debian --machinereadable | Select-String '^VMState="(.*)"'
  if ($etat.Matches[0].Groups[1].Value -eq "poweroff") { break }
  Start-Sleep -Seconds 3
}
& $vb snapshot seria-debian take "VM-neuve" --description "Debian 13 neuve : SSH, sudo, Ansible. Sans Docker, UFW ni projet."
& $vb startvm seria-debian --type gui
Stop-Transcript | Out-Null
Write-Host "Terminé : instantané VM-neuve pris, VM redémarrée."
