# SAÉ 5.02 – Seria fictif conteneurisé et déployé avec Ansible

Projet individuel (IUT de Roanne, R&T) : déploiement automatisé d'une application
web « Seria » fictive (parcours fibre NRO → PM → PBO → plateau client) et d'un
générateur de dossier (synoptique Excel, feuille de route).

> README en cours de rédaction : il est complété à chaque étape du projet.

## Objectif
Monter, depuis une VM Ubuntu vierge, toute la chaîne avec **une seule commande
Ansible**, de façon reproductible et idempotente.

## Prérequis
- Ubuntu 26.04 (VM de contrôle et cible)
- Ansible installé (`ansible --version`)
- Accès `sudo`

## Lancement (sera complété)
```bash
ansible-playbook site.yml --ask-vault-pass
```

## Avancement
Voir `docs/avancement.md`.
