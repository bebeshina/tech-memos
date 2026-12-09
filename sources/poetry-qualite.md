---
title: Poetry, ruff, mypy, pytest
tags: python, poetry, qualité, git
desc: Commandes de la brique Extract, à lancer depuis le répertoire du paquet.
date: 2026-12-09
---

## Règle numéro un

Tout passe par `poetry run`. Un `python`, `pytest` ou `mypy` nu utilise l'interpréteur du shell, pas celui du venv Poetry : cause la plus fréquente d'erreurs qui n'existent pas.

```bash
poetry env info --path                # où Poetry a installé
which python                          # ce que le shell utilise
# si différents : deactivate, puis poetry run

eval $(poetry env activate)           # activer le venv (Poetry 2.x)
poetry config virtualenvs.in-project true   # crée .venv dans le projet
```

## Séquence après une modification

```bash
poetry run ruff format src/
poetry run ruff check src/
poetry run mypy src/
poetry run pytest
git add -A && git commit
```

Après modification du `pyproject.toml`, ajouter en tête : `poetry check && poetry lock && poetry install`.

## Poetry

```bash
poetry check                          # manifeste valide et cohérent
poetry install                        # dépendances + groupe dev
poetry install --only main            # production : ne doit PAS installer ruff/mypy/pytest
poetry lock && poetry install         # après toute modification du manifeste

poetry add requests                   # production
poetry add --group dev pytest ruff mypy
poetry remove dotenv                  # attention : python-dotenv ≠ dotenv

poetry show --tree
poetry run pip show -f common         # ce qui est RÉELLEMENT installé, et où
poetry env list
poetry build                          # valide le layout src/
```

## Exécuter

```bash
poetry run python -m extract_from_aircall    # OK : imports relatifs actifs
poetry run python src/.../__main__.py        # À ÉVITER : casse les imports
poetry run python -m extract_from_aircall ; echo "code de sortie : $?"
```

Codes de sortie : `0` succès · `1` rejouable (API indisponible) · `2` non rejouable (configuration absente, intervention humaine).

```bash
poetry run python -c "import common; print(common.__file__)"   # ModuleNotFoundError ?
poetry run pip list | grep -i extract
```

## ruff

```bash
poetry run ruff format src/
poetry run ruff format --check src/   # vérifie sans modifier (CI)
poetry run ruff check src/
poetry run ruff check --fix src/
rm -rf .ruff_cache                    # résultat figé
```

Trouve : noms non définis (F821), imports inutilisés, syntaxe, style. Ne trouve **pas** les erreurs de signature ni de type : c'est `mypy`.

## mypy

```bash
poetry run mypy src/
rm -rf .mypy_cache && poetry run mypy src/    # message persistant après correction
touch src/common/py.typed             # fichier VIDE, à committer
ls -la src/common/py.typed            # 0 octet
```

```toml
include = [{ path = "src/common/py.typed", format = ["sdist", "wheel"] }]

[tool.mypy]
python_version = "3.12"
strict = true
```

| Message | Cause |
|---|---|
| `missing library stubs or py.typed marker` | `py.typed` absent du paquet importé |
| `has no attribute "X"` | constante de module appelée via `self.` |
| `Incompatible types in assignment` | attribut du parent écrasé par la sous-classe |
| `has no attribute` après `with` | `__enter__` annoté `-> ClasseDeBase` au lieu de `-> Self` |

## pytest

```bash
poetry run pytest
poetry run pytest -v                  # détail
poetry run pytest -x                  # stop au premier échec
poetry run pytest -k "retry"          # filtre par nom
poetry run pytest tests/test_http.py::test_429_puis_succes
poetry run pytest --cov=src --cov-report=term
poetry run pytest --lf                # rejoue les derniers échecs
```

Contrôle d'une suite : muter une ligne (ex. `min` → `max` dans le plafonnement de `Retry-After`) et vérifier qu'un test rougit. Si tout reste vert, la suite ne protège rien.

## Vérifications rapides

```bash
python3 -m py_compile src/common/http.py
find . -name "*.py" -not -path "*/.venv/*" -exec python3 -m py_compile {} \;
python3 -c "import tomllib; tomllib.load(open('pyproject.toml','rb'))"   # TOML valide ?
```

## Git

```bash
git status --short
git check-ignore -v src/common/py.typed    # quelle règle ignore ce fichier ?
git ls-files | grep __pycache__            # caches suivis ?
git rm -r --cached __pycache__             # retirer du suivi sans effacer
git log -p -n 50 | grep -Ei "password|token|BEGIN .*PRIVATE KEY"   # filet à secrets
```

Après un renommage ou un changement de signature :

```bash
grep -rn "ancien_nom" src/ tests/
grep -n "_wait(" src/                 # tous les appels d'une fonction modifiée
```

## Environnement d'exécution

```bash
cp .env.example .env                  # valeurs bidon uniquement
# JAMAIS de vrai secret dans un export en ligne de commande : il reste dans ~/.bash_history
```

Contrôle avant production : l'application doit démarrer **sans aucun fichier local**.

```bash
mv .env .env.bak
APP_ENV=preprod AIRCALL_BASE_URL=… AIRCALL_USER=… AIRCALL_PASSWORD=… \
  poetry run python -m extract_from_aircall
# puis retirer une variable : doit afficher son nom et sortir en code 2
```

## Mettre à jour les dépendances

```bash
poetry show --outdated                # paquets avec une version plus récente
poetry update requests                # un paquet, dans les bornes déclarées
poetry update                         # tout, puis relancer toute la séquence de qualité
poetry env use python3.12             # choisir l'interpréteur du venv
poetry env remove --all               # repartir d'un venv vierge, puis poetry install
```

## Diagnostiquer plus finement

```bash
poetry run ruff check --statistics src/    # nombre d'erreurs par règle
poetry run ruff check --select F821 src/   # une seule règle (ici : noms non définis)
poetry run mypy --strict src/common/http.py
poetry run pytest -s                  # affiche les print() des tests
poetry run pytest --pdb               # ouvre le débogueur au premier échec
poetry run pytest --collect-only -q   # liste les tests sans les lancer
```
