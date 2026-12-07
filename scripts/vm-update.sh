#!/usr/bin/env bash
# Lance uniquement update.yml dans la VM (mots de passe demandés, gardés en mémoire, supprimés à la sortie).
set -u
cd "$HOME/sae502-seria" || exit 1
umask 077
T=$(mktemp -d /dev/shm/seria.XXXXXX)
trap 'rm -rf "$T"' EXIT
read -r -s -p "Mot de passe Vault : " VP; echo; printf '%s' "$VP" > "$T/vault"; unset VP
read -r -s -p "Mot de passe sudo (BECOME) : " BP; echo; printf '%s' "$BP" > "$T/become"; unset BP
ansible-playbook update.yml --vault-password-file "$T/vault" --become-password-file "$T/become" | tail -n 12
