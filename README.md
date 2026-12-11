# SAÉ 5.02 – Seria fictif conteneurisé et déployé avec Ansible

Projet individuel (IUT de Roanne, R&T). Déploiement automatisé d'une application web
« Seria » fictive : un référentiel réseau (câbles, tronçons de 4 fibres, boîtiers, soudures,
adresses) dont l'application **calcule le chemin fibre du NRO au site client**, puis génère le
**dossier de raccordement** : un classeur Excel de deux onglets (*Synoptique* et *Dossier travaux*).

## Fonctionnement de l'application
- Le référentiel fictif est décrit dans `inventory/group_vars/all/referentiel.yml` et chargé en base par le rôle `seed`
  (empreinte comparée : rien n'est rejoué s'il n'a pas changé ; sinon remplacement en une transaction).
- Une **demande** = un câble + un client. Le chemin est calculé une seule fois (règles P1 fibre déjà soudée,
  P2 soudure droite, P3 soudure croisée ; choix de la fibre qui demande le moins de soudures ; échec si le câble est saturé).
- Le **dossier** est enregistré avec son résultat, sa date et l'empreinte du référentiel : il n'est jamais recalculé.
- Les règles sont testées sans conteneur : `pip install pytest pyyaml flask openpyxl psycopg2-binary requests && pytest tests`.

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
| `seria-generator` | produit le classeur Excel du dossier (2 onglets) | back | – |
| `seria-db` | PostgreSQL : référentiel, demandes, dossiers | back | volume `seria_db_data` |

Seul le proxy publie des ports. Le réseau `back` est `internal` : la base n'est pas joignable de l'extérieur.

## Prérequis
- Debian 13 (ou Ubuntu) avec `sudo`, Ansible (testé avec ansible-core 2.19) et accès Internet.
- Collections Ansible : `community.docker`, `community.crypto`, `community.general` (incluses dans le paquet Debian `ansible`).

## Installation sur une machine neuve (depuis GitHub)
Sur un Debian 13 neuf (sudo, Ansible et accès Internet en IPv4) :
```bash
sudo apt-get install -y git
git clone https://github.com/Mathiasjct/sae502-seria.git
bash sae502-seria/scripts/vm-demo.sh
```
`vm-demo.sh` demande les mots de passe (Vault, sudo, base de données), crée le coffre Vault puis
déroule les 6 étapes : installation, idempotence, mise à jour, sauvegarde/restauration, santé, sinistre.
Depuis le poste Windows, `scripts/demo.ps1` fait la même chose dans la VM par SSH.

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
- `site.yml` : playbook principal (ordre : common, docker, network, db, seed, generator, app, proxy, verify).
- `roles/` : un rôle par fonction, avec tags (`--tags db,app`).
- `inventory/group_vars/all/vars.yml` : toutes les variables non sensibles (ports, images, noms).
- `inventory/group_vars/all/vault.yml` : secrets chiffrés (non fourni, voir lancement).

## Variables utiles (sans modifier les tâches)
`app_port`, `proxy_https_port`, `db_image`, `app_version`, `project_dir`, `app_force_rebuild`.

## État d'avancement
Voir `docs/avancement.md`.

## Démonstration

1. Premier déploiement : `ansible-playbook site.yml --ask-vault-pass --ask-become-pass`
2. Seconde exécution (idempotence) : même commande, résultat attendu `changed=0`.
3. Mise à jour ciblée de l'application : `ansible-playbook update.yml --ask-vault-pass --ask-become-pass`
4. Sauvegarde puis restauration (avec contrôle) : `ansible-playbook playbooks/test-restauration.yml --ask-vault-pass --ask-become-pass`
5. Reprise après sinistre (volumes supprimés, redéploiement, restauration) : `ansible-playbook playbooks/test-sinistre.yml -e confirm_teardown=oui --ask-vault-pass --ask-become-pass`
6. Accès à l'application depuis l'hôte : `https://127.0.0.1:9443` (redirection VirtualBox 9443 vers 443 ; certificat auto-signé ; le port 8443 était déjà utilisé sur le poste hôte). Créer une demande dans l'interface, ouvrir le dossier (synoptique) et télécharger l'Excel.

Preuves : `docs/preuves.md`. Dépannage et limites : `docs/depannage.md`.
