---
title: Brique Extract : pièges de revue
tags: python, revue, qualité
desc: Réflexes, vérifications de routine et pièges rencontrés lors des revues.
date: 2026-12-09
---

🔴 bloquant · 🟠 fonctionnel · 🟡 forme

## Les réflexes

1. **Une sous-classe ajoute, elle ne remplace pas.** Aucun extracteur ne contient de session, de boucle de reprise ni de `time.sleep`.
2. **Valider au bord**, avant le réseau. Tester que *rien n'est parti*, pas seulement qu'une exception est levée.
3. **Ce qui finit dans un log ou une exception est publié** : ni secret, ni donnée personnelle, ni query string.
4. **Le point d'entrée est le seul à toucher l'environnement** : pas de `load_dotenv()` en bibliothèque.
5. **Face à une API tierce, un garde-fou** : borne de pages, détection de position figée, plafond sur les attentes.
6. **Avec un gestionnaire d'environnement, tout passe par lui** (`poetry run`).
7. **Renommer ou déplacer : Python ne prévient pas.** `grep` avant de sauvegarder.
8. **Lire une erreur d'outil avant de la contourner.** Vérifier qu'une option supprime le problème et pas seulement son signalement.
9. **Committer ce qui ne se régénère pas** : `py.typed`, `pyproject.toml`, `.gitlab-ci.yml`. Pas `.mypy_cache`, `__pycache__`, `.env`.
10. **La fiabilité vient de l'outillage**, pas de la concentration : détecter au plus tôt.

## Vérifications de routine

```bash
poetry check                          # manifeste valide
poetry lock && poetry install         # après toute modification du manifeste
poetry run ruff format src/
poetry run ruff check src/            # noms, imports, syntaxe
poetry run mypy src/                  # types et signatures
poetry run pytest                     # puis muter une ligne : un test doit rougir
poetry run python -m <paquet>         # smoke test, jamais en CI
```

## Transport HTTP

| Point | Correctif |
|---|---|
| 🔴 URL au segment dupliqué : `/v1/calls/calls/123` | `base_url` = racine seule, le chemin est ajouté par les méthodes |
| 🔴 Paramètre `session` accepté puis ignoré | `self._session = session or requests.Session()` |
| 🔴 `session.auth = {"Authorization": …}` | `auth` ≠ `headers` : `session.headers["Authorization"] = …` |
| 🔴 `timeout` commenté : attente infinie | ne jamais commenter une ligne de sécurité pour débloquer un test |
| 🟠 `Retry-After` : `int()` échoue sur une date HTTP | accepter secondes **et** date, plafonner à 120 s |
| 🟠 Erreurs réseau (`ConnectionError`, `Timeout`) non retentées | les intercepter dans la boucle de reprise |
| 🟠 Rejeu aveugle d'un POST | rejeu sur 429 seulement si non idempotent |
| 🟠 Un seul timeout pour connexion et lecture | tuple `(min(10, timeout), timeout)` |
| 🟠 `time.sleep(6)` dans la logique métier | la temporisation appartient au transport |
| 🟠 Pas de pagination | générateur + garde-fou anti-boucle |
| 🟠 Query string dans les messages d'erreur | assainir l'URL, sans supprimer le contexte |

## Données, dates, fichiers

| Point | Correctif |
|---|---|
| 🔴 `to_unix_strict("…Z")` rejette les horodatages UTC | si `tzinfo` présent : retour direct ; ne valider que les entrées naïves |
| 🔴 Heure ambiguë (bascule d'hiver) acceptée | comparer `utcoffset()` avec `fold=1` |
| 🔴 Aucune persistance de position | `load_position` / `save_position`, écriture atomique |
| 🟠 Écriture non atomique, sans encodage | répertoire configurable, `encoding="utf-8"`, `.part` puis `rename` |
| 🟠 Identifiants non validés avant le réseau | valider au bord (entier > 0, rejeter `bool`) |
| 🟠 Sous-domaine interpolé dans l'hôte | `require_subdomain()` avec expression régulière |

## Code et packaging

| Point | Correctif |
|---|---|
| 🔴 `from __future__ import annotations` pas en première instruction | toujours le premier du fichier |
| 🔴 `_REQUIRED_ENV = ("token")` est une chaîne | virgule : `("token",)` |
| 🔴 `common` non importable : modules dans `src/` | `src/common/` + `packages = [{include="common", from="src"}]` |
| 🔴 `requests` importé mais non déclaré | l'ajouter ; installer dans un venv vierge pour vérifier |
| 🔴 `self.AIRCALL_BASE_URL` : constante de module appelée comme attribut | `require_env(ENV_BASE_URL)` |
| 🔴 `base_url` et `_session` écrasés après `super().__init__()` | une sous-classe ajoute |
| 🔴 `IndentationError` : corps de méthode sorti de la classe | `py_compile` avant chaque commit |
| 🔴 Nom exporté dans `__init__.py` mais inexistant ou mal orthographié | importer le paquet après chaque modification |
| 🔴 Signature changée, appels laissés à l'ancien format | `grep -n "_wait(" src/` avant de sauvegarder |
| 🟠 `load_dotenv()` dans une bibliothèque | uniquement dans `__main__.py`, si `APP_ENV=dev` |
| 🟠 `__enter__ -> BaseApiClient` casse le typage des sous-classes | `-> Self` (Python ≥ 3.11) |
| 🟡 Variables d'environnement en minuscules | `MAJUSCULES` avec préfixe (Linux est sensible à la casse) |
| 🟡 Pas de `.gitignore` | le créer en premier : `.env`, `__pycache__`, `data/`, `*.csv` |

## Outillage et environnement

| Point | Correctif |
|---|---|
| 🔴 `poetry install && python3 -c "…"` : deux Python différents | toujours `poetry run …` |
| 🔴 `python3 fichier.py` au lieu de `python -m paquet` | `-m` résout un module installé et active les imports relatifs |
| 🔴 Venv manuel à la racine ≠ venv Poetry | `poetry env info --path` ; ou `virtualenvs.in-project true` |
| 🔴 `poetry.lock` non régénéré après modification du manifeste | `poetry lock && poetry install` |
| 🔴 TOML invalide : clés sans valeur | `clé = valeur`, toujours ; `poetry check` |
| 🔴 `dotenv` au lieu de `python-dotenv` | paquet différent sur PyPI ; en dépendance de **dev** |
| 🔴 mypy : « missing library stubs or py.typed marker » | `src/common/py.typed` (vide) + `include` ; vérifier par `ls` |
| 🟠 Outils de dev en dépendances de production | groupe dev ; `poetry install --only main` pour vérifier |
| 🟠 `ruff` ne voit pas les erreurs de signature | `ruff` **et** `mypy --strict` |

## Contrôles par grep

Chaque réflexe a sa vérification : aucun de ces motifs ne doit apparaître dans un extracteur.

```bash
grep -rnE "time\.sleep|for attempt in range" src/    # réflexe 1 : pas de reprise maison
grep -rn "load_dotenv" src/                          # réflexe 4 : seulement dans __main__.py
grep -rnE "print\(|logging\..*(token|password|url)" src/   # réflexe 3 : rien de sensible dans les logs
grep -rn "ancien_nom" src/ tests/                    # réflexe 7 : après un renommage
find . -name "*.py" -not -path "*/.venv/*" -exec python3 -m py_compile {} \;
```
