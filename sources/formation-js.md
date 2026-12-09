---
title: Formation JavaScript : programme
tags: javascript, formation, web
desc: Plan de la formation, pour retrouver où un sujet a été traité.
date: 2026-12-09
---

## Introduction et historique

- Origines de JavaScript (Netscape, ECMAScript)
- Réputation et popularité du langage
- Domaines d'application (web, serveur, mobile)

## Frameworks et bibliothèques

- Inventaire de l'écosystème JavaScript
- Bibliothèques utilitaires (Lodash, Axios)
- Frameworks légers (Alpine, Svelte)
- Frameworks majeurs (React/Next, Vue/Nuxt, Astro)

## Outils de développement

- Console et DevTools du navigateur
- Visual Studio Code et extensions recommandées
- ESLint et conventions de code
- Allusion à TypeScript

## Node.js et gestionnaires de packages

- Node.js : exécution JavaScript côté serveur
- NPM : installation, initialisation et commandes
- Gestion des dépendances (`package.json`, `npx`)
- Alternatives (pnpm, Deno, Bun)
- Outils de build (Vite, Babel)
- Hot Module Reloading et développement
- Node.js avec Express
- Concepts : compilateur, runtime, bundler

## Gestion des fichiers et modules

- Balises script (`src`, `defer`, `async`)
- ES Modules (`import` / `export`)
- Imports dynamiques
- Fichiers de configuration

## Types primitifs et données

- Déclaration de variables (`var`, `let`, `const`)
- Conversions et types de données
- Nombres, nombres flottants et séparateurs numériques
- Chaînes de caractères et template literals
- Expressions régulières
- Dates et internationalisation
- Opérateurs (égalités, ternaire, nullish coalescing)

## Fonctions et portée

- Déclaration et utilisation des fonctions
- Arrow functions
- Arguments et valeurs par défaut
- Déstructuration dans les paramètres
- Hoisting et scope

## Objets et structures de données

- Objets : création et manipulation
- Accès aux propriétés et chaînage optionnel
- JSON : format et conversion
- Constructeurs, prototypes et classes
- Déstructuration et property shorthand

## Tableaux et collections

- Méthodes de manipulation de tableaux
- Itérations (`for...in`, `for...of`, `forEach`, `map`)
- `reduce` et opérations avancées
- Spread operator
- `Map`, `WeakMap`, `Set` et `WeakSet`

## Manipulation du DOM

- Concepts de base (`window`, `document`, `this`)
- Variables globales (navigateur vs Node.js)
- Sélection d'éléments
- Modification du contenu et du style
- Animations CSS
- Gestion des formulaires et `FormData`
- Media queries et `scrollIntoView`
- Redirection avec `document.location`

## Gestion des événements

- Écouteurs d'événements
- Event bubbling et délégation
- `preventDefault` et `stopPropagation`
- Target et différenciation des événements
- Événements clavier et `dataset`
- `setTimeout` et `setInterval`

## Asynchronisme et promesses

- Event loop : fonctionnement
- Promesses et chaînage
- `then`, `catch`, `finally`
- `async` et `await`
- Éviter le callback hell

## Communication avec les API

- Protocoles et architecture REST
- Méthodes d'accès aux API
- Fetch API : utilisation et syntaxe
- Gestion de JSON avec fetch
- Outils de débogage d'API

## Performance et débogage

- Notions de performance
- Onglet Performance des DevTools
- Debugger et live expressions
- Bonnes pratiques (DRY, KISS)

## Web Storage API

- `localStorage` et `sessionStorage`
- Fonctions de l'API
- Stockage de données structurées
- Précautions et notion d'origine
- Cas d'usage pratiques
- Inspection via DevTools

## Ressources complémentaires

- Documentation et sites de référence
- Communauté et veille technologique

## Commandes Node et npm du programme

```bash
node -v && npm -v                     # versions installées
node fichier.js                       # exécuter un script
node --watch fichier.js               # relancer à chaque modification
npm init -y                           # crée package.json
npm install lodash                    # ajoute une dépendance
npm install -D eslint                 # dépendance de développement
npm run dev                           # script défini dans package.json
npx eslint .                          # lancer un outil sans l'installer globalement
npm create vite@latest mon-app        # nouveau projet Vite
npm outdated                          # dépendances à mettre à jour
```

Raccourcis DevTools : `F12` ouvre les outils, `Ctrl+Maj+C` sélectionne un élément, `Ctrl+Maj+J` ouvre la console.
