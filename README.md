# SAÉ 5.02 – Seria fictif conteneurisé et déployé avec Ansible

Projet individuel (IUT de Roanne, R&T) : déploiement automatisé d'une application
web « Seria » fictive (parcours fibre NRO → PM → PBO → plateau client) et d'un
générateur de dossier (synoptique Excel, feuille de route).

> README en cours de rédaction : il est complété à chaque étape du projet.

## Objectif
Monter, depuis une VM Ubuntu vierge, toute la chaîne avec **une seule commande
Ansible**, de façon reproductible et idempotente.

## Prérequis
- Debian 13 « trixie » (VM de contrôle et cible, VirtualBox), utilisateur avec `sudo`
- Ansible installé (`ansible --version`) : testé avec ansible-core 2.19
- Accès `sudo`

## Lancement (sera complété)
```bash
ansible-playbook site.yml --ask-vault-pass
```

## Avancement
Voir `docs/avancement.md`.
