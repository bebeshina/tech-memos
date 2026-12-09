---
title: Projet Python avec uv
tags: python, uv, packaging
desc: Structure src layout, pyproject.toml minimal, commandes et pannes courantes. Projet de référence : hebdo.
date: 2026-12-09
---

## Structure

```text
hebdo/
├── .gitignore
├── .python-version      # généré par uv
├── pyproject.toml
├── uv.lock              # À COMMITER
├── README.md
├── .venv/               # JAMAIS commité
├── data/                # hors dépôt
├── src/
│   └── hebdo/           # le package porte le nom du projet
│       ├── __init__.py  # API publique (réexports)
│       ├── cli.py       # interface Typer
│       └── multi.py     # logique métier
└── tests/
    └── test_multi.py    # pas de __init__.py ici
```

Le `src/` oblige à installer le package pour l'importer : on teste ce qui sera livré. Ne pas nommer un module comme son package (`hebdo/hebdo.py`), ni une fonction comme un module importé dans le même fichier.

## pyproject.toml minimal

```toml
[project]
name = "hebdo"
version = "0.1.0"
description = "On demand multi script"
readme = "README.md"
requires-python = ">=3.12"
dependencies = ["pandas>=3.0", "typer>=0.12"]

[project.scripts]                  # crée la commande `hebdo`
hebdo = "hebdo.cli:app"

[build-system]                     # SANS ceci : projet non installable
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]   # le code est sous src/
packages = ["src/hebdo"]

[dependency-groups]
dev = ["pytest>=8", "ruff>=0.6"]

[tool.pytest.ini_options]
testpaths = ["tests"]

[tool.ruff]
line-length = 100
```

Les quatre causes d'échec d'installation :

1. Pas de `[build-system]`.
2. `packages` placé dans `[project]` (syntaxe Poetry) : sans effet.
3. Chemin de package différent de l'arborescence réelle.
4. `[project.scripts]` ajouté après installation : réinstaller.

Les bornes de version sont indicatives : vérifier sur PyPI et dans `uv.lock`.

## Fichiers d'accompagnement

```python
# src/hebdo/__init__.py
from __future__ import annotations

from .multi import get_multi_strict   # import RELATIF

__all__ = ["get_multi_strict"]
```

```python
# src/hebdo/cli.py
import typer

from hebdo.multi import get_multi_strict

app = typer.Typer()


@app.command()
def multi(mois: int, semaine: int) -> None:
    print(get_multi_strict(f"{mois:02d}{semaine:02d}"))   # print, pas return


if __name__ == "__main__":
    app()
```

```python
# tests/test_multi.py
from hebdo import get_multi_strict


def test_import_fonctionne():
    assert callable(get_multi_strict)
```

```text
# .gitignore
.venv/
__pycache__/
*.py[cod]
.pytest_cache/
.ruff_cache/
dist/
build/
*.egg-info/
.env
data/
```

## Commandes

```bash
uv init --package hebdo               # nouveau projet (src layout)
cd hebdo
uv venv
source .venv/bin/activate             # Windows : .venv\Scripts\activate
uv sync                               # dépendances + groupe dev + le projet
uv pip install -e .                   # installation éditable seule
```

```bash
uv add pandas                         # met à jour pyproject.toml et uv.lock
uv add --dev pytest
uv remove pandas
uv lock --upgrade                     # remonte les versions dans les bornes
```

```bash
uv run hebdo 9 4                      # sans activer le venv
uv run python -m hebdo.cli 9 4
uv run pytest
uv run ruff check .
```

Modifier `pyproject.toml` (dépendance, `[project.scripts]`) impose de relancer `uv sync`.

## Données et dépôt

`data/` reste hors dépôt. Pour les tests, des données synthétiques dans `tests/fixtures/`. Pas de chemin relatif en dur comme `"data/hebdo/"` : passer par une option CLI ou une variable d'environnement. Aucun secret dans le dépôt.

## Pannes courantes

| Message | Cause |
|---|---|
| `AttributeError: 'function' object has no attribute …` | une fonction porte le nom d'un module importé dans le même fichier |
| `ModuleNotFoundError` avec `python main.py` | code sous `src/` sans projet installé, ou nom importé ≠ nom du package |
| `ModuleNotFoundError` avec le lanceur `typer` | un console script met son propre répertoire sur `sys.path`, pas le répertoire courant |
| `commande introuvable` | venv non activé (pas de `(.venv)` dans l'invite) ou projet non installé |
| `SyntaxError` sur `import .multi import x` | écrire `from .multi import x` |
| `TypeError: Cannot reset_index inplace on a Series` | `value_counts().reset_index()` sans `inplace` |

## Réflexe en cas de blocage

```bash
which python                          # pointe dans .venv/bin ?
uv pip list | grep hebdo              # projet installé ?
ls .venv/bin/hebdo                    # point d'entrée présent ?
python -c "import sys; print(sys.path[0])"
```

Puis : le nom importé est-il le nom réel du package ? Le `[build-system]` existe-t-il ?

## Versions de Python et outils

```bash
uv python list                        # versions disponibles et installées
uv python install 3.12
uv python pin 3.12                    # écrit .python-version
uv tree                               # arbre des dépendances
uv sync --locked                      # échoue si uv.lock n'est plus à jour (CI)
uv build                              # construit wheel et sdist dans dist/
uv run --with rich python script.py   # dépendance temporaire, sans modifier le projet
uvx ruff check .                      # lancer un outil sans l'installer dans le projet
uv cache clean                        # vider le cache
```
