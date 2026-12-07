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

## Preuve 6 : démonstration complète (scripts/demo.ps1, 07/12/2026)

Enchaînement unique, mots de passe saisis à l'invite (aucun secret dans le dépôt) :

| Étape | Résultat |
|-------|----------|
| 1. `site.yml` (convergence) | ok=41 changed=0 failed=0 |
| 2. `site.yml` (2e exécution, idempotence) | ok=41 changed=0 failed=0 |
| 3. `update.yml` (mise à jour ciblée) | ok=14 changed=0 failed=0 |
| 4. `test-restauration.yml` | « Restauration vérifiée : 4 parcours retrouvés », failed=0 |
| 5. Santé HTTPS (hôte, port 9443) | `{"db":"ok","status":"ok"}` |

Journal : `Documents\sae502-logs\demo-20261207-153759.log`.

## Preuve 7 : génération du dossier de raccordement (07/12/2026)

Commande (depuis l'hôte, via HTTPS) : `curl -k https://127.0.0.1:9443/api/parcours/PAR-0001/dossier -o dossier_PAR-0001.zip` (script `scripts/test-dossier.ps1`).

- Réponse `200 OK`, `Content-Type: application/zip`, 9 696 octets.
- `synoptique.xlsx` : chaîne NRO-ROA-01 → PM-ROA-0101 → PBO-ROA-0101-A → client (180 m de câble).
- `feuille_de_route.xlsx` : 5 étapes (étude, PM, PBO, tirage, recette).
- Les données proviennent de PostgreSQL via l'application puis le générateur.

## Preuve 8 : démonstration complète du modèle réaliste (07/12/2026, scripts/demo.ps1)

Nouveau modèle : référentiel (5 câbles, tronçons de 4 fibres, soudures, adresses) chargé par le rôle `seed`, calcul du chemin (règles P1/P2/P3), dossiers enregistrés avec résultat figé, classeur Excel à deux onglets (Synoptique, Dossier travaux).

| Étape | Résultat |
|---|---|
| 1. `site.yml` | ok=46 changed=0 failed=0 (pile déjà convergée par le déploiement précédent) |
| 2. `site.yml` (idempotence) | ok=46 changed=0 failed=0 |
| 3. `update.yml` | ok=16 changed=0 failed=0 |
| 4. `test-restauration.yml` | ok=24 failed=0 : demande créée, classeur Excel généré, sauvegarde, suppression, restauration, dossier retrouvé avec son résultat |
| 5. Santé HTTPS | `{"db":"ok","status":"ok"}` |
| 6. `test-sinistre.yml` | ok=71 failed=0 : volumes supprimés, redéploiement complet (`seed` recharge le référentiel), restauration ; « Reprise après sinistre vérifiée : dossier DOS-0004 retrouvé avec son résultat d'origine » |

Calcul à blanc vérifié via l'API (`/api/cables/CAB-03/chemin`) : P3 au BPE-31 (F1 vers F3), P2 au BPE-32 (F3 vers F3), 2 soudures à créer.
Tests sans conteneur : `pytest tests` (7 cas de calcul du chemin et un test de l'application avec base simulée).
