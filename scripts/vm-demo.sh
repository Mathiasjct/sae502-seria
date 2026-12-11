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
export ANSIBLE_FORCE_COLOR=1
exec > >(tee "$HOME/demo-vm.log") 2>&1
# Machine neuve : collections Ansible et secrets créés à la première exécution.
ansible-galaxy collection install -r requirements.yml 2>&1 | tail -n 3
V=inventory/group_vars/all/vault.yml
if [ ! -f "$V" ]; then
  echo "== Création du Vault (machine neuve) =="
  read -r -s -p "Mot de passe de la base (8 caractères minimum) : " DBPW; echo
  printf 'vault_db_password: "%s"\n' "$DBPW" > "$T/plain.yml"; unset DBPW
  ansible-vault encrypt "$T/plain.yml" --vault-password-file "$T/vault" --output "$V"
fi
step() { echo; echo "================ $1 ================"; }
step "1/6 Premier lancement / convergence : site.yml";            ansible-playbook site.yml $A
step "2/6 Seconde exécution (idempotence, changed=0 attendu)";    ansible-playbook site.yml $A
step "3/6 Mise à jour ciblée : update.yml";                       ansible-playbook update.yml $A | tail -n 4
step "4/6 Sauvegarde, suppression, restauration";                 ansible-playbook playbooks/test-restauration.yml $A | tail -n 6
step "5/6 Santé de l'application (HTTPS)";                        curl -k -s https://localhost/health; echo
step "6/6 Reprise après sinistre (volumes supprimés, redéploiement, restauration)"; ansible-playbook playbooks/test-sinistre.yml -e confirm_teardown=oui $A | tail -n 12
step "Santé finale"; curl -k -s https://localhost/health; echo
