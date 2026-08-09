"""
Script d'import des données ANSD nettoyées vers PostgreSQL/PostGIS.

À exécuter manuellement UNE FOIS que les fichiers ont été déposés dans
db/data_raw/ (visible dans le conteneur backend sous /app/data_raw) :

    docker compose exec backend python -m app.import_data

Fichiers attendus dans db/data_raw/ :
- regions.geojson      : géométries des 14 régions (FeatureCollection,
                          chaque feature avec properties.nom)
- indicateurs.csv       : colonnes région, distance_sante, mortalite,
                          acces_eau_electricite, densite (une ligne par région,
                          nom de région identique à regions.geojson)
"""

import json
import os

import pandas as pd

from app.db import get_connection
from app.integrite import calculer_hash_fichier, enregistrer_hash

DATA_DIR = "/app/data_raw"
REGIONS_FILE = os.path.join(DATA_DIR, "regions.geojson")
INDICATEURS_FILE = os.path.join(DATA_DIR, "indicateurs.csv")


def importer_regions(conn):
    with open(REGIONS_FILE, encoding="utf-8") as f:
        geojson = json.load(f)

    with conn.cursor() as cur:
        for feature in geojson["features"]:
            nom = feature["properties"]["nom"]
            geom_json = json.dumps(feature["geometry"])
            cur.execute(
                """
                INSERT INTO regions (nom, geom)
                VALUES (%s, ST_Multi(ST_SetSRID(ST_GeomFromGeoJSON(%s), 4326)))
                ON CONFLICT (nom) DO UPDATE SET geom = EXCLUDED.geom;
                """,
                (nom, geom_json),
            )
    conn.commit()
    print(f"[ok] {len(geojson['features'])} régions importées depuis regions.geojson")


def importer_indicateurs(conn):
    df = pd.read_csv(INDICATEURS_FILE)

    with conn.cursor() as cur:
        for _, row in df.iterrows():
            cur.execute("SELECT id FROM regions WHERE nom = %s;", (row["region"],))
            resultat = cur.fetchone()
            if resultat is None:
                print(f"[attention] région '{row['region']}' absente de regions.geojson — ligne ignorée")
                continue
            region_id = resultat["id"]

            cur.execute(
                """
                INSERT INTO indicateurs
                    (region_id, distance_sante, mortalite, acces_eau_electricite, densite)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (region_id) DO UPDATE SET
                    distance_sante = EXCLUDED.distance_sante,
                    mortalite = EXCLUDED.mortalite,
                    acces_eau_electricite = EXCLUDED.acces_eau_electricite,
                    densite = EXCLUDED.densite;
                """,
                (region_id, row["distance_sante"], row["mortalite"],
                 row["acces_eau_electricite"], row["densite"]),
            )
    conn.commit()
    print(f"[ok] {len(df)} lignes d'indicateurs importées depuis indicateurs.csv")


def certifier_fichiers_source(conn):
    """Calcule et enregistre l'empreinte SHA-256 de chaque fichier source
    importé (Module 3 — certification)."""
    for chemin, source in [(REGIONS_FILE, "regions.geojson"), (INDICATEURS_FILE, "indicateurs.csv")]:
        hash_valeur = calculer_hash_fichier(chemin)
        enregistrer_hash(conn, os.path.basename(chemin), hash_valeur, source="ANSD")
        print(f"[ok] empreinte SHA-256 enregistrée pour {os.path.basename(chemin)} : {hash_valeur[:16]}...")


def main():
    conn = get_connection()
    try:
        importer_regions(conn)
        importer_indicateurs(conn)
        certifier_fichiers_source(conn)
    finally:
        conn.close()
    print("Import terminé.")


if __name__ == "__main__":
    main()
