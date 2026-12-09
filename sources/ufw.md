---
title: UFW : pare-feu
tags: ufw, réseau, sécurité, linux
desc: Remise à zéro et règles de base du pare-feu.
date: 2026-12-09
---

## Configuration de base

```bash
sudo ufw reset                        # efface toutes les règles et désactive ufw
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow in on lo
sudo ufw allow out on lo
sudo ufw deny in from 127.0.0.0/8     # après la règle sur lo : l'ordre compte
sudo ufw logging medium
sudo ufw enable
sudo ufw status verbose
```

> [!WARN] Connecté en SSH, autoriser le port **avant** `ufw enable` : `sudo ufw allow 22/tcp`. Sinon, la prochaine connexion est refusée.

## Ouvrir un port

```bash
sudo ufw allow 22/tcp                           # SSH
sudo ufw allow from <ip> to any port 8000 proto tcp   # un seul client (ex. vLLM)
sudo ufw status numbered
sudo ufw delete <numéro>
```

## Contrôler

```bash
sudo ufw status numbered              # règles avec leur numéro
sudo ufw show added                   # règles ajoutées, telles que saisies
sudo tail -f /var/log/ufw.log         # paquets bloqués (logging activé)
sudo ss -ltnp                         # ports réellement à l'écoute
```

## Autres règles utiles

```bash
sudo ufw limit 22/tcp                 # SSH avec freinage des tentatives répétées
sudo ufw allow from 192.168.1.0/24    # tout le sous-réseau local
sudo ufw deny 23/tcp
sudo ufw delete allow 8000/tcp        # supprimer par description (ou par numéro)
```

## Suspendre ou recharger

```bash
sudo ufw disable                      # coupe le pare-feu, garde les règles
sudo ufw reload                       # relit les règles
```
