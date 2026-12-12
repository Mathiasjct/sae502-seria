# Preuves de fonctionnement (VM Debian 13, VirtualBox)

Toutes les commandes sont lancées depuis la VM `seria-debian` (SSH 127.0.0.1:2222). Les mots
de passe sont saisis à l'invite : aucun secret n'est dans le dépôt.

## Preuve 1 : premier déploiement (07/12/2026, modèle initial)
`ansible-playbook site.yml --ask-vault-pass --ask-become-pass`

Résultat : `ok=42 changed=27 failed=0`. Le rôle `verify` valide les 4 conteneurs, la
redirection HTTP vers HTTPS, `/health`, l'API, la génération du dossier ZIP et la
non-exposition du port 5432.

## Preuve 2 : seconde exécution, idempotence (07/12/2026)
Même commande, après correction du rôle `proxy` (la demande de certificat, module « pipe »,
se déclarait toujours changée) : `ok=41 changed=0 failed=0`.

## Preuve 3 : accès depuis l'hôte
Redirection VirtualBox 127.0.0.1:9443 vers le port 443 de la VM.
`curl.exe -k https://127.0.0.1:9443/health` renvoie `{"db":"ok","status":"ok"}`.

## Preuve 4 : démonstration complète du modèle réaliste (07/12/2026, scripts/demo.ps1)

Modèle : référentiel (5 câbles, tronçons de 4 fibres, soudures, adresses) chargé par le rôle
`seed`, calcul du chemin (règles P1/P2/P3), dossiers enregistrés avec résultat figé, classeur
Excel à deux onglets (Synoptique, Dossier travaux).

| Étape | Résultat |
|---|---|
| 1. `site.yml` | ok=46 changed=0 failed=0 (pile déjà convergée) |
| 2. `site.yml` (idempotence) | ok=46 changed=0 failed=0 |
| 3. `update.yml` | ok=16 changed=0 failed=0 |
| 4. `test-restauration.yml` | ok=24 failed=0 |
| 5. Santé HTTPS | `{"db":"ok","status":"ok"}` |
| 6. `test-sinistre.yml` | ok=71 failed=0, dossier DOS-0004 retrouvé |

Calcul à blanc vérifié via l'API (`/api/cables/CAB-03/chemin`) : P3 au BPE-31 (F1 vers F3),
P2 au BPE-32 (F3 vers F3), 2 soudures à créer. Tests sans conteneur : `pytest tests`
(7 cas de calcul du chemin et un test de l'application avec base simulée).

## Preuve 5 : démonstration complète rejouée (11/12/2026, scripts/demo.ps1)

| Étape | Résultat |
|---|---|
| 1. `site.yml` | ok=46 changed=1 failed=0 |
| 2. `site.yml` (idempotence) | ok=46 changed=0 failed=0 |
| 3. `update.yml` | ok=16 changed=0 failed=0 |
| 4. `test-restauration.yml` | ok=24 changed=6 failed=0 |
| 5. Santé HTTPS | `{"db":"ok","status":"ok"}` |
| 6. `test-sinistre.yml` | ok=71 changed=13 failed=0 ; « Reprise après sinistre vérifiée : dossier DOS-0006 retrouvé avec son résultat d'origine » ; santé finale ok |

Journal d'hôte : `Documents\sae502-logs\demo-20261211-111051.log`. Depuis cette date,
`scripts/vm-demo.sh` écrit aussi la sortie complète d'Ansible dans `~/demo-vm.log` sur la VM.

## Installation sur machine neuve
`scripts/reinitialiser-vm.ps1` remet la VM dans l'état d'un Debian 13 neuf (SSH, sudo et
Ansible seulement : ni Docker, ni UFW, ni projet) et prend un instantané. `scripts/vm-demo.sh`
crée alors le coffre Vault, installe les collections puis déroule les 6 étapes. Cette
installation exige un accès Internet en IPv4 depuis la VM (paquets Debian, images Docker).

### Preuve 6 : installation complète sur machine neuve (11/12/2026, 15:21)
Instantané `VM-neuve-dns` (Debian 13 avec SSH, sudo et Ansible ; sans Docker, UFW ni projet),
Wi-Fi en partage de connexion, IPv4 fonctionnel. Journal : `sae502-logs/demo-20261211-152125.log`.

| Étape | Résultat |
|---|---|
| 1/6 `site.yml` (première convergence, Docker installé depuis les dépôts Debian 13) | ok=48 changed=26 failed=0 |
| 2/6 seconde exécution (idempotence) | ok=46 changed=0 failed=0 |
| 3/6 `update.yml` | ok=16 changed=0 failed=0 |
| 4/6 sauvegarde, suppression, restauration | ok=24 changed=7 failed=0 |
| 5/6 santé HTTPS | `{"db":"ok","status":"ok"}` |
| 6/6 reprise après sinistre | ok=71 changed=13 failed=0, dossier DOS-0002 retrouvé avec son résultat d'origine |

Incident de préparation : la carte Wi-Fi du poste hôte était en IP fixe (192.168.122.1, passerelle
hors sous-réseau), ce qui coupait l'IPv4 ; retour en DHCP, puis installation sans erreur.

### Preuve 7 : installation sur machine neuve depuis GitHub (11/12/2026, 15:37)
Même instantané `VM-neuve-dns`. Cette fois la VM récupère le projet avec
`git clone https://github.com/Mathiasjct/sae502-seria.git` (`scripts/demo.ps1` ne copie plus rien depuis
Windows) puis lance `scripts/vm-demo.sh`. Journal : `sae502-logs/demo-20261211-153719.log`.

| Étape | Résultat |
|---|---|
| 1/6 `site.yml` (première convergence) | terminée sans tâche en échec (récapitulatif absent du journal Windows) |
| 2/6 seconde exécution (idempotence) | ok=46 changed=0 failed=0 |
| 3/6 `update.yml` | ok=16 changed=0 failed=0 |
| 4/6 sauvegarde, suppression, restauration | ok=24 changed=7 failed=0 |
| 5/6 santé HTTPS | `{"db":"ok","status":"ok"}` |
| 6/6 reprise après sinistre | ok=71 changed=13 failed=0, dossier DOS-0002 retrouvé |

### Preuve 8 : test fonctionnel complet de l'application (12/12/2026, `scripts/test-complet.ps1`)
Tests unitaires : `pytest tests` donne 8 réussis (calcul du chemin P1/P2/P3, échec, référentiel incohérent,
parcours complet avec Excel). Test sur la VM déployée, après un redémarrage brutal de la VM
(les 4 conteneurs sont revenus seuls, politique `unless-stopped`), via HTTPS (redirection 9443) :

| Contrôle | Résultat |
|---|---|
| `/health` | 200, `{"db":"ok","status":"ok"}` |
| `/api/cables` | 200, 5 câbles (CAB-01 à CAB-05) |
| Calcul à blanc des 5 câbles | CAB-01 et CAB-05 : fibre existante (P1) ; CAB-02 et CAB-03 : soudures à créer (P2/P3) ; CAB-04 : échec (saturation) |
| Création d'une demande par câble (`POST /api/demandes`) | 201 ×5 |
| Résultat enregistré identique au calcul à blanc | 5 sur 5 |
| Page du dossier avec synoptique SVG | 200 ×5 |
| Classeur Excel (onglets Synoptique et Dossier travaux) | 200 ×5, contenu relu : tronçons, fibres, adresses, soudures à créer, motif d'échec |
| Câble inconnu / client absent / dossier inconnu / Excel d'un dossier inconnu | 404 / 400 / 404 / 404 |

Observation : la date de la demande dans l'Excel était affichée en heure UTC (15:40 pour 16:40 à Paris) ; corrigé ensuite (heure de Paris, voir la preuve 9).

### Preuve 9 : installation neuve depuis GitHub avec le correctif d'heure, puis test complet (12/12/2026, 17:23)
Instantané `VM-neuve-dns-v2` (même Debian 13 neuf que `VM-neuve-dns`, avec en plus 4 vCPU, 6 Go de RAM et
l'interface de paravirtualisation `hyperv`, voir le dépannage). La VM clone le dépôt à la révision `b3444af`
(correctif de date), puis `scripts/vm-demo.sh`. Journal : `sae502-logs/demo-20261212-172325.log`.

| Étape | Résultat |
|---|---|
| 1/6 `site.yml` (première convergence, Docker 26.1.5, 4 conteneurs) | terminée sans tâche en échec |
| 2/6 seconde exécution (idempotence) | ok=46 changed=0 failed=0 |
| 3/6 `update.yml` | ok=16 changed=0 failed=0 |
| 4/6 sauvegarde, suppression, restauration | ok=24 changed=7 failed=0 |
| 5/6 santé HTTPS | `{"db":"ok","status":"ok"}` |
| 6/6 reprise après sinistre | ok=71 changed=13 failed=0, dossier DOS-0002 retrouvé avec son résultat d'origine |

Test fonctionnel complet (`scripts/test-complet.ps1`) sur cette installation : 34 réponses, tous les codes
attendus (health 200, 5 câbles, 5 demandes 201, 5 dossiers JSON/page SVG/Excel 200, négatifs 404/400/404/404).

Contrôle du correctif d'heure : le JSON de DOS-0003 donne `cree_le` = `Sat, 12 Dec 2026 16:29:30 GMT` ; l'onglet
Synoptique de l'Excel affiche « Date de la demande » = `12/12/2026 17:29` et la page du dossier « 12/12/2026 à 17:29 »
(heure de Paris, UTC+1 en décembre), pour DOS-0003 comme pour DOS-0007.
Remarque : l'horloge de la VM, restaurée depuis un instantané, retardait d'environ 12 minutes sur celle de Windows ;
les dates affichées suivent l'horloge de la VM. Une VM qui tourne en continu n'a pas ce décalage.

### Preuve 10 : installation neuve et test complet sur le partage de connexion du téléphone (12/12/2026, 18:09)
Poste hôte connecté au partage de connexion (IPv4 rétabli en DHCP ; accès à `deb.debian.org`, GitHub et au registre
Docker vérifiés avant l'installation). Instantané `VM-neuve-dns-v2` restauré, projet cloné depuis GitHub puis
`scripts/vm-demo.sh`. Journal : `sae502-logs/demo-20261212-180923.log`. Durée totale : 9 minutes.

| Étape | Résultat |
|---|---|
| 1/6 `site.yml` | terminée sans tâche en échec |
| 2/6 seconde exécution (idempotence) | ok=46 changed=0 failed=0 |
| 3/6 `update.yml` | ok=16 changed=0 failed=0 |
| 4/6 sauvegarde, suppression, restauration | ok=24 changed=7 failed=0 |
| 5/6 santé HTTPS | `{"db":"ok","status":"ok"}` |
| 6/6 reprise après sinistre | ok=71 changed=13 failed=0, dossier DOS-0002 retrouvé avec son résultat d'origine |

Test fonctionnel complet (`scripts/test-complet.ps1`) : 34 réponses, tous les codes attendus (health 200, 5 demandes 201,
5 dossiers JSON/page SVG/Excel 200, négatifs 404/400/404/404 ; DOS-0006 en échec pour CAB-04, les 4 autres en succès).
Date de la demande : JSON `17:18:33 GMT`, Excel et page `12/12/2026 18:18` (heure de Paris), horloge de la VM à l'heure.
