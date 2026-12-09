---
title: Transfert de fichiers vers un serveur
tags: ssh, scp, rsync, serveur
desc: Copier un projet sur un serveur distant en excluant le venv.
date: 2026-12-09
---

## Copier un dossier

> [!WARN] `scp` n'a pas d'option `--exclude`. La commande d'origine `scp -rp inference/ --exclude ".venv" …` est invalide : pour exclure, utiliser `rsync`.

```bash
# Avec exclusion : rsync (par SSH, port 22)
rsync -av --exclude '.venv' inference/ test_inference_server:~/Git/inference/

# Sans exclusion : scp
scp -rp inference/ test_inference_server:~/Git
```

`test_inference_server` est un alias défini dans `~/.ssh/config`. Le `/` final de `inference/` copie le **contenu** du dossier.

## Contrôler avant d'envoyer

```bash
rsync -avn --exclude '.venv' inference/ test_inference_server:~/Git/inference/   # -n : simulation
```

## Préparer l'accès SSH

```bash
ssh-copy-id <user>@<hôte>             # installe la clé publique, fin des mots de passe
ssh test_inference_server             # tester l'alias
```

```text
# ~/.ssh/config
Host test_inference_server
    HostName <ip ou nom>
    User ubuntu
    IdentityFile ~/.ssh/<clé>
    Port 22
```

## Autres cas

```bash
scp fichier.txt test_inference_server:~/Git/            # un fichier vers le serveur
scp test_inference_server:~/Git/resultat.csv .          # du serveur vers ici
scp -P 2222 fichier.txt <user>@<hôte>:~/                # autre port (P majuscule pour scp)
rsync -avz --progress inference/ test_inference_server:~/Git/inference/   # compresse, affiche l'avancement
rsync -av --partial --progress gros_fichier.bin test_inference_server:~/   # reprend un transfert interrompu
rsync -av -e "ssh -p 2222" src/ <user>@<hôte>:~/dest/  # autre port avec rsync
```

> [!WARN] `rsync --delete` supprime côté destination ce qui n'existe plus à la source. Toujours le lancer d'abord avec `-n`.
