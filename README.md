# Plateforme ALTIORA de Business Plan

Plateforme full‑stack (Flask + React + PostgreSQL) pour la conception, la validation et l'export de business plans.

## Acteurs

- **Client** (porteur de projet) : fournit les informations, reçoit le business plan finalisé.
- **Consultant** (ALTIORA) : pilote le dossier — questionnaire, hypothèses, calculs, IA, révision, soumission, export.
- **Direction** (ALTIORA) : supervise, valide, suit la qualité.
- **Moteur financier** (service Python) : CA, charges, bénéfice, flux de trésorerie, BFR, plan de financement, seuil de rentabilité.
- **IA Claude** (Anthropic) : rédige les 7 sections narratives du business plan.

## Stack

- **Backend** : Python 3.11+, Flask 3, SQLAlchemy, Alembic, JWT, marshmallow, anthropic SDK, python‑docx, openpyxl, WeasyPrint
- **Frontend** : Vite, React 18, TypeScript, React Router, TanStack Query, Zustand, Tailwind + shadcn/ui, Recharts, React Hook Form + zod
- **Base de données** : PostgreSQL 16

## Démarrage rapide

### Avec Docker

```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
docker compose up --build
```

- API : http://localhost:5000
- Web : http://localhost:5173
- Postgres : localhost:5432

### Comptes de démo (créés par le seed)

| Rôle | Email | Mot de passe |
|---|---|---|
| Direction | `direction@altiora.local` | `Direction123!` |
| Consultant | `consultant@altiora.local` | `Consultant123!` |
| Client | `client@example.local` | `Client123!` |

### Sans Docker (dev local)

```bash
# Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
flask db upgrade
python seed.py
flask run

# Frontend
cd ../frontend
npm install
cp .env.example .env
npm run dev
```

## Architecture

Voir [ARCHITECTURE.md](./ARCHITECTURE.md) (extrait du plan de conception) ou directement le code :

- `backend/app/services/financial_engine.py` — moteur financier
- `backend/app/services/ai_service.py` — intégration Claude
- `backend/app/services/exporters/` — exports DOCX / PDF / XLSX
- `frontend/src/pages/consultant/` — parcours consultant

## Tests

```bash
cd backend && pytest -q
cd frontend && npm run build
```
