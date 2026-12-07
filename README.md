# SAÉ 5.02 – Seria fictif conteneurisé et déployé avec Ansible

Projet individuel (IUT de Roanne, R&T). Déploiement automatisé d'une application web
« Seria » fictive (parcours fibre NRO → PM → PBO → client) qui génère le **dossier de
raccordement** (synoptique et feuille de route au format Excel).

## Architecture

```
Internet ──443──> [ proxy Nginx ] ──┐        réseau seria_front
                                    v
                              [ app Flask ] ──────────┐
                                    │                 │   réseau seria_back (interne)
                          [ db PostgreSQL ]   [ générateur Excel ]
```

| Conteneur | Rôle | Réseaux | Persistance |
|---|---|---|---|
| `seria-proxy` | HTTPS, redirection 80→443 | front | – |
| `seria-app` | interface web et API | front + back | – |
| `seria-generator` | produit synoptique.xlsx et feuille_de_route.xlsx | back | – |
| `seria-db` | PostgreSQL, données fictives | back | volume `seria_db_data` |

Seul le proxy publie des ports. Le réseau `back` est `internal` : la base n'est pas joignable de l'extérieur.

## Prérequis
- Debian 13 (ou Ubuntu) avec `sudo`, Ansible (testé avec ansible-core 2.19) et accès Internet.
- Collections Ansible : `community.docker`, `community.crypto`, `community.general` (incluses dans le paquet Debian `ansible`).

## Lancement

1. Créer le fichier de secrets chiffré (modèle : `inventory/group_vars/all/vault.yml.example`) :
   ```bash
   ansible-vault create inventory/group_vars/all/vault.yml
   ```
   contenu : `vault_db_password: "<mot de passe d'au moins 8 caractères>"`
2. Déployer tout le projet avec une seule commande :
   ```bash
   ansible-playbook site.yml --ask-vault-pass --ask-become-pass
   ```
3. Ouvrir `https://127.0.0.1/` (certificat auto-signé : avertissement du navigateur normal).

## Structure
- `site.yml` : playbook principal (ordre : common, docker, network, db, generator, app, proxy, verify).
- `roles/` : un rôle par fonction, avec tags (`--tags db,app`).
- `inventory/group_vars/all/vars.yml` : toutes les variables non sensibles (ports, images, noms).
- `inventory/group_vars/all/vault.yml` : secrets chiffrés (non fourni, voir lancement).

## Variables utiles (sans modifier les tâches)
`app_port`, `proxy_https_port`, `db_image`, `app_version`, `project_dir`, `app_force_rebuild`.

## État d'avancement
Voir `docs/avancement.md`. Le déploiement n'a pas encore été exécuté de bout en bout sur la VM.

## Démonstration

1. Premier déploiement : `ansible-playbook site.yml --ask-vault-pass --ask-become-pass`
2. Seconde exécution (idempotence) : même commande, résultat attendu `changed=0`.
3. Mise à jour ciblée de l'application : `ansible-playbook update.yml --ask-vault-pass --ask-become-pass`
4. Sauvegarde puis restauration (avec contrôle) : `ansible-playbook playbooks/test-restauration.yml --ask-vault-pass --ask-become-pass`
5. Accès à l'application depuis l'hôte : `https://127.0.0.1:9443` (redirection VirtualBox 9443 vers 443 ; certificat auto-signé ; le port 8443 était déjà utilisé sur le poste hôte).

Preuves : `docs/preuves.md`. Dépannage et limites : `docs/depannage.md`.
