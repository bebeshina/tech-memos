---
title: Venv inférence : poids des paquets
tags: python, venv, vllm, disque
desc: Qui occupe la place dans ~/inference-venv (Python 3.13).
date: 2026-12-09
---

## Mesurer

```bash
cd ~/inference-venv/lib/python3.13/site-packages
du -sh * | sort -h | tail -15         # les 15 plus gros
du -sh ~/inference-venv               # total du venv
pip list | grep -iE "vllm|torch|transformers|triton"
```

## Constat (≈ 7,7 Go pour 383 entrées)

| Paquet | Taille | Version |
|---|---|---|
| `nvidia` (bibliothèques CUDA) | 3,0 Go | |
| `torch` | 1,2 Go | 2.11.0+cu130 |
| `vllm` | 726 Mo | 0.26.0 |
| `triton` | 641 Mo | 3.6.0 |
| `nvidia_cutlass_dsl` | 449 Mo | 4.6.0 |
| `tokenspeed_triton` | 273 Mo | |
| `tilelang` | 189 Mo | |
| `llvmlite` | 162 Mo | |
| `xgrammar` | 114 Mo | |
| `flashinfer` | 91 Mo | 0.6.14 |

Autres versions : `transformers` 5.14.1 (58 Mo), `numpy` 2.4.6, `fastapi` 0.136.3.

Les bibliothèques CUDA et `torch` pèsent plus de la moitié du venv : prévoir ce volume avant de créer un second venv sur le même disque.

## Récupérer de la place

```bash
df -h ~                               # espace disque restant
du -sh ~/.cache/pip                   # cache de téléchargement
pip cache purge                       # le vider
pip uninstall <paquet>                # retirer un paquet inutile
```

## Figer et recréer l'environnement

```bash
pip freeze > requirements.txt         # versions exactes installées
pip check                             # dépendances cohérentes ?
pip show vllm                         # version, dépendances, emplacement

python3 -m venv ~/inference-venv-neuf
source ~/inference-venv-neuf/bin/activate
pip install -r requirements.txt       # télécharge de nouveau plusieurs Go
```

Les versions `+cu130` de `torch` doivent rester alignées avec le driver NVIDIA installé (`nvidia-smi` affiche la version CUDA maximale prise en charge).
