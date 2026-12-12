# Dépannage

| Symptôme | Cause probable | Action |
|---|---|---|
| `Decryption failed (no vault secrets...)` | mauvais mot de passe Vault | relancer avec le bon mot de passe, ou recréer `vault.yml` |
| `Host key verification failed` sur 127.0.0.1:2222 | autre VM déjà utilisée sur ce port | `ssh-keygen -R "[127.0.0.1]:2222"` |
| `vault_db_password` manquant ou trop court | Vault absent ou secret < 8 caractères | recréer le Vault (voir README) |
| Conteneur `unhealthy` | base ou service non prêt | `docker logs <conteneur>`, relancer le playbook |
| Port 443 inaccessible depuis l'hôte | redirection VirtualBox absente | ajouter 127.0.0.1:9443 vers VM:443 |
| Tâches Ansible figées, `soft lockup` sur la console de la VM | VM sans fenêtre visible (démarrage headless) ou PC sur batterie : Windows la ralentit | démarrer la VM avec sa fenêtre, ne pas la réduire, brancher le PC ; si cela persiste (messages `rcu_preempt self-detected stall` ou `Possible timer handling issue`) : `VBoxManage modifyvm seria-debian --paravirtprovider hyperv --cpus 4 --memory 6144` VM éteinte, et exclure VirtualBox de la limitation d'énergie de Windows (`powercfg /powerthrottling disable /path <exe>`) |
| `Temporary failure resolving` ou délai dépassé vers `*.debian.org` | réseau de l'hôte sans IPv4 (NAT VirtualBox = IPv4 seulement) | utiliser un réseau avec Internet en IPv4 ; `VBoxManage modifyvm seria-debian --natdnshostresolver1 on` si seul le DNS échoue |

## Limites connues
- Maquette de laboratoire : données fictives, certificat auto-signé, pas d'authentification.
- Une seule VM : le playbook s'applique à la machine elle-même (connexion locale).
- Le référentiel est rechargé par le rôle `seed` uniquement s'il change (empreinte) ; les demandes et dossiers ne sont jamais touchés.
- Le premier déploiement sur une VM neuve a besoin d'Internet (paquets Debian, images Docker).
