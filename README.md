# TrustStat

Plateforme intelligente de valorisation et d'analyse des données statistiques
de l'ANSD — Hackathon Challenge Open Data ANSD, 20 ans de l'ANSD (2026).

## Démarrer le projet (3 commandes, identiques sur les 3 machines)

**Prérequis : Docker Desktop installé** (voir docker.com/products/docker-desktop).

```bash
git clone https://github.com/khaliloullah01/truststat.git
cd truststat
cp .env.example .env
docker compose up --build
```

Après quelques secondes :
- Frontend (carte) : http://localhost:8080
- API backend : http://localhost:5000/api/health
- Base de données : accessible sur le port 5432 (via psql/pgAdmin si besoin)

Pour arrêter : `docker compose down` (les données restent, grâce au volume `pgdata`).

## Importer les données ANSD

Une fois les fichiers `regions.geojson` et `indicateurs.csv` déposés dans
`db/data_raw/` (voir format attendu dans `backend/app/import_data.py`) :

```bash
docker compose exec backend python -m app.import_data
```

Ce script importe les régions, les indicateurs, et enregistre l'empreinte
SHA-256 de chaque fichier source dans le registre d'intégrité.

## Structure du projet

```
truststat/
├── docker-compose.yml      # orchestre les 3 services (db, backend, frontend)
├── .env.example             # variables d'environnement (copier en .env)
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── __init__.py      # factory Flask
│       ├── db.py            # connexion PostgreSQL
│       ├── routes.py        # endpoints API (/api/regions, /api/verify, ...)
│       ├── indice.py        # Module 1 — calcul de l'indice de vulnérabilité
│       ├── integrite.py     # Module 3 — certification SHA-256
│       └── import_data.py   # script d'import manuel des données ANSD
├── frontend/
│   ├── index.html
│   ├── css/style.css
│   └── js/main.js           # Module 2 — carte Leaflet
└── db/
    ├── init/01_schema.sql   # schéma exécuté automatiquement au 1er démarrage
    └── data_raw/            # déposer ici les CSV/GeoJSON ANSD nettoyés
```

## Répartition des rôles

| Personne | Dossier principal | Responsabilité |
|---|---|---|
| **Khalil** | `backend/app/routes.py`, `integrite.py` | API, sécurité, registre SHA-256 |
| **Ndèye Kébé** | `backend/app/indice.py`, `import_data.py`, `db/data_raw/` | Données, calcul de l'indice, IA |
| **Ndèye Marie** | `frontend/` | Carte, tableaux de bord |

## Workflow Git

- Branche `main` = version stable.
- Chacune travaille sur sa branche (`backend`, `frontend`, `data-ia`).
- Merge régulier vers `main` (au moins matin/soir) pour limiter les conflits.
- Ne jamais commit le fichier `.env` (déjà dans `.gitignore`).

## Commandes utiles

| Commande | Effet |
|---|---|
| `docker compose up --build` | (re)construit et démarre les 3 services |
| `docker compose logs backend` | logs du backend (debug) |
| `docker compose exec backend bash` | terminal dans le conteneur backend |
| `docker compose exec db psql -U truststat_user -d truststat` | terminal PostgreSQL |
| `docker compose down` | arrête les conteneurs (garde les données) |
