# Preuves de fonctionnement (VM Debian 13, VirtualBox)

Toutes les commandes sont lancées depuis la VM `seria-debian` (SSH 127.0.0.1:2222).

## 1. Premier déploiement
`ansible-playbook site.yml --ask-vault-pass --ask-become-pass`

Résultat : `ok=42 changed=27 failed=0`. Le rôle `verify` valide les 4 conteneurs,
la redirection HTTP vers HTTPS, `/health`, l'API (4 parcours), la génération du
dossier ZIP et la non-exposition du port 5432.

## 2. Seconde exécution (idempotence)
Même commande, après correction du rôle `proxy` (la demande de certificat, module
« pipe », se déclarait toujours changée) :

Résultat : `ok=41 changed=0 failed=0`.

## 3. Sauvegarde et restauration
`ansible-playbook playbooks/test-restauration.yml --ask-vault-pass --ask-become-pass`

Déroulé : comptage des parcours, `pg_dump`, suppression volontaire de PAR-0004,
contrôle (3 parcours), restauration, contrôle final.
Résultat : « Restauration vérifiée : 4 parcours retrouvés » (`ok=19 failed=0`).

## 4. Mise à jour ciblée
`ansible-playbook update.yml --ask-vault-pass --ask-become-pass` : à tester sur la VM.
(voir `update.yml`).

## 5. Accès depuis l'hôte
Redirection VirtualBox 127.0.0.1:9443 vers le port 443 de la VM.
`curl.exe -k https://127.0.0.1:9443/health` renvoie `{"db":"ok","status":"ok"}`.
