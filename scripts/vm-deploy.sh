#!/usr/bin/env bash
# Lancement du déploiement depuis la VM (exécuté par deploy-vm.ps1).
# Aucun secret n'est écrit dans ce fichier : ils sont saisis à l'exécution.
set -u
cd "$HOME/sae502-seria" || exit 1
echo "== python3-docker disponible ? =="
apt-cache policy python3-docker | head -3
echo "== Collections Ansible =="
ansible-galaxy collection install -r requirements.yml
V=inventory/group_vars/all/vault.yml
if [ ! -f "$V" ]; then
  echo "== Création du Vault =="
  read -r -s -p "Mot de passe de la base (8 caractères minimum) : " DBPW; echo
  umask 077
  printf 'vault_db_password: "%s"\n' "$DBPW" > /tmp/vault_plain.yml
  unset DBPW
  ansible-vault encrypt /tmp/vault_plain.yml --output "$V"
  rm -f /tmp/vault_plain.yml
fi
echo "== Déploiement =="
ansible-playbook site.yml --ask-vault-pass --ask-become-pass
