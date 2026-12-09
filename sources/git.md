---
title: Git : mettre à jour sa branche
tags: git
desc: Récupérer les nouveautés de main dans une branche de travail.
date: 2026-12-09
---

## Intégrer main dans sa branche

```bash
# 1. Mettre à jour main en local
git checkout main
git pull origin main

# 2. Basculer sur sa branche et récupérer les nouveautés
git checkout feature/something
git merge main
```

## Avant de commencer

```bash
git status                            # arbre propre ?
git stash                             # mettre de côté les modifications en cours
git stash pop                         # les récupérer après le merge
git branch -a                         # branches locales et distantes
git fetch origin                      # voir ce qui a changé sans rien fusionner
```

## Si le merge signale des conflits

```bash
git status                            # fichiers « both modified »
# éditer les fichiers : garder une version entre <<<<<<< ======= >>>>>>>
git add <fichier>
git commit                            # termine le merge
git merge --abort                     # ou tout annuler et revenir avant le merge
```

## Publier et contrôler

```bash
git push origin feature/something
git log --oneline --graph -10         # l'historique en un coup d'œil
git diff main...HEAD --stat           # ce que la branche apporte par rapport à main
```

Variante à historique linéaire : `git rebase main` à la place de `git merge main`, uniquement sur une branche que personne d'autre n'utilise.
