# Met à jour l'application dans la VM (update.yml) après une modification locale.
Set-Location "$HOME\Documents\sae502-seria"
scp -P 2222 -r roles inventory playbooks scripts site.yml update.yml requirements.yml ansible.cfg rt@127.0.0.1:/home/rt/sae502-seria/
ssh -t -p 2222 rt@127.0.0.1 "bash ~/sae502-seria/scripts/vm-update.sh"
Start-Process "https://127.0.0.1:9443/"
