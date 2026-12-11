#!/usr/bin/env bash
# Remet la VM dans l'état « machine neuve » : un Debian 13 avec SSH, sudo et Ansible,
# qui n'a jamais reçu le projet. Supprime Docker (images, volumes), UFW, /opt/seria
# et la copie du projet. Éteint la VM à la fin (pour prendre l'instantané « VM-neuve »).
set -u
echo "== Réinitialisation de la VM en machine neuve =="
sudo -v || exit 1
PAQUETS="docker.io docker-compose python3-docker containerd runc ufw"
if sudo apt-get -s purge $PAQUETS 2>/dev/null | grep -q '^Remv ansible'; then
  echo "Abandon : la purge supprimerait Ansible."; exit 1
fi
sudo systemctl stop docker.socket docker containerd 2>/dev/null
sudo ufw --force disable 2>/dev/null
sudo ufw --force reset 2>/dev/null
sudo DEBIAN_FRONTEND=noninteractive apt-get purge -y $PAQUETS
sudo DEBIAN_FRONTEND=noninteractive apt-get autoremove -y --purge
sudo rm -rf /opt/seria /var/lib/docker /var/lib/containerd /etc/docker
rm -rf "$HOME/sae502-seria" "$HOME/demo-vm.log"
echo "== Contrôle =="
command -v docker >/dev/null && echo "ERREUR : docker présent" || echo "docker : absent (OK)"
command -v ufw >/dev/null && echo "ERREUR : ufw présent" || echo "ufw : absent (OK)"
command -v ansible-playbook >/dev/null && echo "ansible : présent (OK)" || echo "ERREUR : ansible absent"
[ -e /opt/seria ] && echo "ERREUR : /opt/seria existe" || echo "/opt/seria : absent (OK)"
echo "== Extinction de la VM dans 5 s =="
sleep 5
sudo poweroff
