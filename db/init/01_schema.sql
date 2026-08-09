-- Exécuté automatiquement par l'image postgis/postgis au tout premier
-- démarrage du conteneur "db" (mécanisme docker-entrypoint-initdb.d).

CREATE EXTENSION IF NOT EXISTS postgis;

-- Les 14 régions du Sénégal, avec leur géométrie (limites administratives)
CREATE TABLE IF NOT EXISTS regions (
    id      SERIAL PRIMARY KEY,
    nom     TEXT NOT NULL UNIQUE,
    geom    GEOMETRY(MultiPolygon, 4326) NOT NULL
);

-- Les 4 variables brutes utilisées pour calculer l'indice de vulnérabilité
-- sanitaire (une ligne par région)
CREATE TABLE IF NOT EXISTS indicateurs (
    id                      SERIAL PRIMARY KEY,
    region_id               INTEGER NOT NULL REFERENCES regions(id) ON DELETE CASCADE,
    distance_sante          NUMERIC NOT NULL,   -- distance moyenne aux établissements de santé (km)
    mortalite               NUMERIC NOT NULL,   -- taux de mortalité maternelle et infantile
    acces_eau_electricite   NUMERIC NOT NULL,   -- % population avec accès eau + électricité
    densite                 NUMERIC NOT NULL,   -- densité de population (hab/km²)
    UNIQUE (region_id)
);

-- Registre d'intégrité : une empreinte SHA-256 par fichier source importé
CREATE TABLE IF NOT EXISTS registre_hash (
    id              SERIAL PRIMARY KEY,
    nom_fichier     TEXT NOT NULL,
    hash            TEXT NOT NULL,
    source          TEXT,               -- ex: "ANADS", "StatSénégal"
    date_import     TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_regions_geom ON regions USING GIST (geom);
CREATE INDEX IF NOT EXISTS idx_registre_hash_fichier ON registre_hash (nom_fichier);
