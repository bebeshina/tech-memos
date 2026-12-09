---
title: Serveur d'inférence vLLM
tags: vllm, serveur, réseau, ia
desc: Lancer le serveur, lire les ports ouverts, choisir l'adresse d'écoute.
date: 2026-12-09
---

## Lancer le serveur

```bash
source ~/inference-venv/bin/activate
./gemma_vllm.sh                       # script qui contient la commande ci-dessous
```

```bash
vllm serve "google/gemma-4-E4B-it" \
  --max-model-len 4096 \
  --gpu-memory-utilization 0.90 \
  --enforce-eager \
  --max-num-seqs 8
```

Attendre `Application startup complete` dans les logs.

| Option | Rôle |
|---|---|
| `--max-model-len` | longueur de contexte maximale |
| `--gpu-memory-utilization` | part de la mémoire GPU réservée |
| `--enforce-eager` | désactive les CUDA graphs (moins de mémoire) |
| `--max-num-seqs` | requêtes traitées en parallèle |

## Voir ce qui écoute

```bash
ss -planet                            # processus, ports, adresses d'écoute
curl http://127.0.0.1:8000/v1/models  # test depuis le serveur lui-même
```

| Port | Service |
|---|---|
| 22 | SSH (scp passe par là) |
| 21 | FTP |
| 80 / 443 | HTTP / HTTPS |
| 8000 | vLLM (défaut) |

## Choisir l'adresse d'écoute

| Adresse | Accès |
|---|---|
| `127.0.0.1` | depuis le serveur uniquement |
| IP du serveur (`ip a`) | depuis le même sous-réseau |
| `0.0.0.0` | ouvert à tout le monde : à filtrer avec un pare-feu |

Deux instances dans des zones différentes n'ont pas de sous-réseau commun. Un `curl` lancé sur le serveur n'a besoin d'aucune configuration réseau.

```bash
vllm serve <modèle> --host 0.0.0.0 --port 8000
```

## Tester l'API

```bash
curl http://127.0.0.1:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model": "google/gemma-4-E4B-it",
       "messages": [{"role": "user", "content": "Bonjour"}],
       "max_tokens": 50}'
```

Depuis une autre machine : remplacer `127.0.0.1` par l'IP du serveur (voir ci-dessus, et le mémo UFW pour ouvrir le port).

## Garder le serveur en vie après la déconnexion SSH

```bash
tmux new -s vllm                      # lancer vllm dedans ; détacher : Ctrl+b puis d
tmux attach -t vllm                   # y revenir
tmux ls
```

## Surveiller et arrêter

```bash
watch -n 1 nvidia-smi                 # mémoire GPU et processus
ss -ltnp | grep 8000                  # le port est-il à l'écoute ?
pkill -f "vllm serve"                 # arrêter le serveur
```

## Protéger l'accès

```bash
vllm serve <modèle> --host 0.0.0.0 --api-key <jeton>   # les clients envoient Authorization: Bearer <jeton>
```

> [!WARN] Si le démarrage échoue par manque de mémoire GPU : baisser `--gpu-memory-utilization` ou `--max-model-len`, et vérifier avec `nvidia-smi` qu'aucun ancien processus ne tient la mémoire.
