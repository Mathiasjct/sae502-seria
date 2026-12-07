#!/usr/bin/env bash
# Déroule toute la démonstration dans la VM. Les mots de passe sont demandés une seule
# fois, gardés dans des fichiers temporaires (mémoire, mode 600) et supprimés à la sortie.
set -u
cd "$HOME/sae502-seria" || exit 1
umask 077
T=$(mktemp -d /dev/shm/seria.XXXXXX)
trap 'rm -rf "$T"' EXIT
read -r -s -p "Mot de passe Vault : " VP; echo; printf '%s' "$VP" > "$T/vault"; unset VP
read -r -s -p "Mot de passe sudo (BECOME) : " BP; echo; printf '%s' "$BP" > "$T/become"; unset BP
A="--vault-password-file $T/vault --become-password-file $T/become"
step() { echo; echo "================ $1 ================"; }
step "1/5 Premier lancement / convergence : site.yml";            ansible-playbook site.yml $A | tail -n 4
step "2/5 Seconde exécution (idempotence, changed=0 attendu)";    ansible-playbook site.yml $A | tail -n 4
step "3/5 Mise à jour ciblée : update.yml";                       ansible-playbook update.yml $A | tail -n 4
step "4/5 Sauvegarde, suppression, restauration";                 ansible-playbook playbooks/test-restauration.yml $A | tail -n 6
step "5/5 Santé de l'application (HTTPS)";                        curl -k -s https://localhost/health; echo
