# Corrections apportées — Plateforme ALTIORA Business Plan

## Constat initial
Le dossier `frontend/` ne contenait **aucun code source** (`src/`, `index.html`) — uniquement
la configuration (package.json, vite.config.ts, tailwind.config.js, tsconfig). Le backend Flask
était en revanche complet. L'intégralité du frontend React/TypeScript a donc été **construite from
scratch**, en le faisant correspondre exactement aux endpoints, modèles et formats d'erreur du
backend (`backend/app/api/*.py`, `backend/app/models/*.py`, `backend/app/errors.py`).

## Frontend construit (39 fichiers dans `src/`)
- **Auth** : login JWT, refresh automatique via intercepteur axios, session persistée (Zustand)
- **Routing protégé** par rôle (`CLIENT`, `CONSULTANT`, `DIRECTION`) avec redirection
- **Data layer** : un hook React Query par ressource (projects, questionnaire, hypotheses,
  financial, business-plan, validation, dashboard, users) — cache, invalidation, gestion d'erreurs
- **Pages** : Login, Dashboard (contenu différent par rôle), Liste des dossiers, **Détail d'un
  dossier avec 7 onglets** (Aperçu, Questionnaire dynamique généré depuis le schéma backend,
  Hypothèses financières, Moteur financier avec graphiques Recharts + tableau de compte de
  résultat, Business Plan avec édition manuelle et régénération IA section par section, Validation
  direction avec historique, Export docx/pdf/xlsx), Gestion des utilisateurs, File de validation
- **Composants UI** propres (Button, Card, Field, Modal, Badge, Spinner, EmptyState) — pas de
  dépendance à shadcn/ui (non installé dans le projet d'origine)

## Corrections appliquées après compilation/lint réels

1. **`package.json` — dépendances manquantes**
   Le code (et le README) utilisent TanStack Query et la validation zod via react-hook-form, mais
   `@tanstack/react-query` et `@hookform/resolvers` n'étaient pas déclarés. Ajoutés en dépendances.
   `@types/node` ajouté également (nécessaire à la config Vite/TS).

2. **`tailwind.config.js` — plugin manquant**
   Le composant `BusinessPlanTab` utilise les classes `prose` (rendu Markdown) sans le plugin
   `@tailwindcss/typography`, jamais installé ni déclaré. Ajouté en devDependency, importé en ESM
   (le projet est `"type": "module"`, donc `require()` aurait cassé la config).

3. **`src/index.css` — ordre CSS invalide**
   `@import` (police Google Fonts) était placé après les directives `@tailwind`, ce que PostCSS
   rejette (`@import must precede all other statements`). Réordonné.

4. **ESLint absent malgré le script `lint`**
   `package.json` définissait `"lint": "eslint . --ext ts,tsx"` mais ESLint n'était même pas dans
   les dépendances, et aucune configuration n'existait. Ajout d'ESLint 9 (flat config,
   `typescript-eslint`, `eslint-plugin-react-hooks`, `eslint-plugin-react-refresh`) + création de
   `eslint.config.js`. Le script `lint` a aussi été corrigé (`--ext` n'existe plus en flat config).

5. **Deux vraies erreurs React détectées par `eslint-plugin-react-hooks`**
   Dans `QuestionnaireTab` et `BusinessPlanTab`, l'état local était synchronisé depuis les données
   serveur via `useEffect(() => setState(...), [data])`, un anti-pattern qui déclenche un rendu en
   cascade. Corrigé en initialisant l'état directement depuis les props/données déjà chargées, et
   en remontant le composant via une `key` React quand la donnée source change (`updated_at`),
   plutôt que de resynchroniser manuellement.

6. **`HypothesesTab` — variables destructurées inutilisées**
   Avertissements ESLint sur les champs exclus (`id`, `project_id`, `updated_at`,
   `revenue_segments`) lors de la préparation des valeurs de formulaire. Extrait dans une fonction
   `toFormValues` dédiée et la règle `no-unused-vars` a été configurée pour ignorer le préfixe `_`
   (convention déjà utilisée ailleurs dans le code).

7. **Bundle de production trop volumineux**
   La build Vite initiale produisait un seul chunk de 915 Ko (avertissement de Rollup). Ajout de
   `manualChunks` dans `vite.config.ts` pour séparer React, TanStack Query/axios, Recharts et les
   librairies de formulaire — plus petits chunks mis en cache indépendamment.

## Validation effectuée
```
npm install         →  OK (287 → 391 paquets après ajout des dépendances)
npx tsc -b           →  0 erreur
npx eslint .         →  0 erreur, 0 avertissement (après corrections)
npx vite build       →  build de production propre, 5 chunks, aucun avertissement
```

## Corrections backend (nouveau)

Le backend semblait complet mais **ne démarrait même pas** : `create_app()` levait une
`SyntaxError` à l'import. Après correction, j'ai fait tourner l'app réellement (import, routes,
suite pytest, `seed.py`, et les 3 formats d'export) pour traquer tous les bugs runtime, pas
seulement statiques.

1. **`app/services/ai_service.py` — `SyntaxError` bloquant tout le backend**
   Deux chaînes utilisaient `d\\'un` / `l\\'équipe` (antislash doublé) au lieu de `d\'un` /
   `l\'équipe`. `\\` est un antislash littéral, donc la chaîne se refermait prématurément sur le
   guillemet simple suivant → erreur de syntaxe empêchant **tout import de l'application** (aucune
   route ne répondait, `flask run` plantait au démarrage). Corrigé aux deux endroits.

2. **`app/api/financial.py` — `POST /projects/:id/financial/run` renvoyait une 500**
   Le moteur (`YearlyResult.to_dict()`) inclut un champ `year_label` calculé, mais le modèle
   SQLAlchemy `FinancialResult` n'a pas cette colonne (il la recalcule lui-même dans son propre
   `to_dict()`). `FinancialResult(project_id=..., **r.to_dict())` levait donc
   `TypeError: 'year_label' is an invalid keyword argument`. C'est **la route centrale de toute la
   plateforme** (calcul financier) qui était cassée. Corrigé en filtrant ce champ avant
   construction du modèle.

3. **`seed.py` — même bug, empêchait le peuplement de la base de démo**
   Identique au point 2, sur le chemin de seed. Corrigé de la même façon.

4. **Export PDF — `AttributeError: 'super' object has no attribute 'transform'`**
   Bug de dépendance connu et documenté ([Kozea/WeasyPrint#2620](https://github.com/Kozea/WeasyPrint/issues/2620)) :
   `weasyprint==62.3` ne plafonne pas sa dépendance `pydyf`, donc `pip install` installe
   `pydyf>=0.11.0`, une version dont l'API interne casse la génération PDF de WeasyPrint 62.3.
   Épinglé `pydyf<0.11.0` dans `requirements.txt`.

5. **Tests — la suite entière échouait dès le `setup`**
   `pytest-flask` exige que le projet fournisse une fixture `app` ; **`tests/conftest.py`
   n'existait pas du tout**, donc les 4 tests échouaient tous avec `fixture 'app' not found` avant
   même de s'exécuter. Créé `tests/conftest.py` (fixtures `app`/`db`, base SQLite en mémoire
   isolée par test).

6. **`tests/test_api.py` — les tests appelaient une route qui n'existe pas ainsi**
   `_register_and_login` appelait `POST /api/users` sans authentification pour "s'inscrire",
   mais cette route est protégée par `@role_required(DIRECTION)` (il n'y a pas d'inscription
   publique dans ce produit — cohérent avec le reste de l'architecture). Les tests échouaient donc
   avec 401/`KeyError`. Réécrit pour créer les utilisateurs bootstrap directement en base (comme le
   fait `seed.py`), et ajouté deux tests qui vérifient le vrai comportement : la Direction peut
   créer des utilisateurs via l'API, un Consultant ne le peut pas (403).

### Validation effectuée (backend)
```
pip install -r requirements.txt   →  OK
python -m py_compile (tous les .py) → OK
create_app() + url_map             →  OK, 26 routes exposées
pytest tests/ -q                   →  10 passed
python seed.py                     →  OK (comptes démo + dossier "Boulangerie du quartier")
Flux réel (login → projects → financial → dashboard → export docx/xlsx/pdf) → tous 200
```


```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
docker compose up --build
```
Comptes de démonstration : voir `README.md` (créés par `backend/seed.py`).
