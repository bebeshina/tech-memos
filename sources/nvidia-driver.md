---
title: Driver NVIDIA : écran non détecté
tags: nvidia, ubuntu, apt, linux
desc: Second écran HDMI absent après une mise à jour du noyau.
date: 2026-12-09
---

## Cause

Le noyau a été mis à jour (7.0.0-31 → 7.0.0-34) sans que le paquet `linux-modules-nvidia-595-open` correspondant soit installé. Le GPU est alors invisible, et la sortie HDMI branchée dessus aussi.

## Diagnostic

```bash
xrandr --query                        # sorties vidéo connectées ou non
nvidia-smi                            # erreur « couldn't communicate… » = driver non chargé
lspci -k | grep -A 3 -i vga           # « Kernel driver in use » absent = module non chargé
journalctl -b | grep -i -E "hdmi|drm|nvidia" | tail -50
prime-select query                    # laptop hybride : intel / nvidia / on-demand
dkms status                           # vide ici : modules précompilés par Ubuntu, pas DKMS
```

Comparer le noyau actif aux modules installés :

```bash
uname -r                              # noyau démarré
dpkg -l | grep -i nvidia              # ii = installé, rc = résidus de config
apt-cache search linux-modules-nvidia-595-open-$(uname -r | sed 's/-generic//')
```

## Réparer

```bash
sudo apt update
sudo apt install linux-modules-nvidia-595-open-$(uname -r)   # ex. …-7.0.0-34-generic
sudo reboot
```

L'installation relance toute la pile NVIDIA (595.84 → 595.91.07) : charge élevée, l'écran peut sembler figé.

## Vérifier après redémarrage

```bash
nvidia-smi                            # driver actif et version
xrandr --query                        # second écran « connected »
```

## Après un arrêt forcé (freeze + bouton power)

```bash
sudo dpkg --audit                     # vide = rien d'à moitié installé
sudo apt --fix-broken install         # « 0 mis à jour, 0 à enlever » = sain
dpkg -l | grep -v ^ii | grep -i nvidia    # « rc » = résidus, sans gravité
grep -i nvidia /var/log/apt/history.log | tail -30
```

## Nettoyage (optionnel)

```bash
sudo apt autoremove --purge           # anciens noyaux et modules
ls -la /lib/modules/<version-orpheline>/
sudo rm -rf /lib/modules/<version-orpheline>/   # seulement si ce noyau n'est plus installé
```

L'avertissement dpkg « le répertoire /lib/modules/<version> n'était pas vide » est bénin : dpkg ne supprime que ses propres fichiers.

## Commandes complémentaires

```bash
nvidia-smi -L                         # GPU détectés, une ligne chacun
lsmod | grep nvidia                   # module noyau chargé ?
sudo modprobe nvidia                  # le charger sans redémarrer (échoue si absent du noyau actif)
sudo dmesg | grep -i nvidia           # erreurs de chargement
ubuntu-drivers devices                # drivers proposés, le recommandé est marqué
echo $XDG_SESSION_TYPE                # wayland ou x11
xrandr --output HDMI-1-0 --auto       # activer une sortie détectée mais éteinte
```

## Démarrer sur l'ancien noyau en attendant

Au démarrage, menu GRUB → « Advanced options » → choisir un noyau antérieur dont le module NVIDIA est installé.

```bash
apt list --installed 2>/dev/null | grep -E "linux-(image|modules-nvidia)"   # noyaux et modules présents
ls /lib/modules                       # versions de noyau ayant un répertoire de modules
```

Pour éviter le décalage à la prochaine mise à jour du noyau, vérifier si un méta-paquet suit le noyau automatiquement :

```bash
apt-cache policy linux-modules-nvidia-595-open-generic
```
