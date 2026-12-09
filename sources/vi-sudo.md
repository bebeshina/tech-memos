---
title: vi et visudo : droits sudo
tags: vi, sudo, arch, linux
desc: Donner les droits sudo à un utilisateur (Arch) et se sortir de vi.
date: 2026-12-09
---

## Donner sudo à un utilisateur

```bash
su -                                  # passer root
visudo                                # édite /etc/sudoers avec contrôle de syntaxe
```

Dans vi : `/%wheel` puis `Entrée` pour trouver la ligne, `0` (début de ligne), `2x` (supprime le `#` et l'espace), `Échap`, `:wq`.

Ligne à obtenir, **sans `#`** et avec le `%` (il désigne un groupe) :

```sudoers
%wheel ALL=(ALL:ALL) ALL
```

Ajouter l'utilisateur au groupe, puis se **déconnecter / reconnecter** :

```bash
usermod -aG wheel <user>              # -a obligatoire, sinon les autres groupes sont perdus
groups <user>                         # wheel doit apparaître
```

Tester depuis la session de l'utilisateur :

```bash
groups                                # wheel dans la session courante ?
sudo whoami                           # doit répondre : root
```

> [!WARN] Garder un second terminal root ouvert tant que `sudo` n'est pas validé. À la sortie, visudo propose `e` (rééditer), `x` (quitter sans sauver), `Q` (forcer, à éviter).

### Variante : un fichier par utilisateur

```bash
visudo -f /etc/sudoers.d/10-<user>
```

```sudoers
<user> ALL=(ALL:ALL) ALL
```

## Vérifier et retirer les droits

```bash
sudo -l                               # ce que l'utilisateur courant peut faire
id <user>                             # groupes de l'utilisateur
getent group wheel                    # membres du groupe wheel
sudo -k                               # oublie le mot de passe mis en cache
sudo -u <autre> <commande>            # exécuter en tant qu'un autre utilisateur
sudo -i                               # shell root complet (équivaut à su -)
gpasswd -d <user> wheel               # retirer du groupe (en root)
visudo -c -f /etc/sudoers.d/10-<user> # contrôler un fichier avant de compter dessus
```

## vi : l'essentiel

| Touche | Effet |
|---|---|
| `Échap` | revenir au mode normal |
| `i` / `a` | insérer avant / après le curseur |
| `0` / `$` | début / fin de ligne |
| `x` / `2x` | supprimer 1 / 2 caractères |
| `dd` | supprimer la ligne |
| `u` / `Ctrl+r` | annuler / rétablir |
| `yy` puis `p` | copier la ligne, la coller dessous |
| `gg` / `G` | début / fin du fichier |
| `:set number` | afficher les numéros de ligne |
| `:%s/ancien/nouveau/g` | remplacer dans tout le fichier |
| `:w` | enregistrer sans quitter |
| `/motif` puis `Entrée` | chercher (`n` : suivant) |
| `:wq` ou `ZZ` ou `:x` | enregistrer et quitter |
| `:q!` | quitter sans enregistrer |

## Bloqué dans « [Command Line] » (E382)

Symptôme : `E382: Cannot write, 'buftype' option is set`. On est dans la fenêtre d'historique de commandes (ouverte par `q:` tapé par erreur), pas dans le fichier.

```text
:q          puis Entrée   ferme cette fenêtre
Ctrl+C                    alternative
```

Puis `:wq` dans le fichier.

## Quitter root

```bash
exit                                  # ou Ctrl+D
whoami                                # prompt : # = root, $ = utilisateur
```

## Dépannage : « <user> is not in the sudoers file »

```bash
su -
grep -n '^%wheel' /etc/sudoers        # la ligne existe, sans # ?
visudo -c                             # attendu : parsed OK
groups <user>                         # wheel présent ?
su - <user>                           # session neuve, puis : sudo whoami
```

Cause la plus fréquente : modification non enregistrée, ou session ouverte avant l'ajout au groupe.

Décommenter sans vi (une seule ligne ciblée, à contrôler ensuite avec `visudo -c`) :

```bash
sed -i 's/^# *%wheel ALL=(ALL:ALL) ALL$/%wheel ALL=(ALL:ALL) ALL/' /etc/sudoers
```
