"""
Module 3 — Certification des données.

Calcule et vérifie l'empreinte SHA-256 d'un jeu de données ANSD, pour garantir
que la donnée utilisée par la plateforme n'a pas été modifiée depuis son import.
"""

import hashlib


def calculer_hash_fichier(chemin_fichier):
    """Calcule le SHA-256 d'un fichier par blocs (évite de charger un gros CSV
    entièrement en mémoire)."""
    sha256 = hashlib.sha256()
    with open(chemin_fichier, "rb") as f:
        for bloc in iter(lambda: f.read(8192), b""):
            sha256.update(bloc)
    return sha256.hexdigest()


def enregistrer_hash(connexion, nom_fichier, hash_valeur, source):
    """Insère une empreinte dans le registre d'intégrité (table registre_hash)."""
    with connexion.cursor() as cur:
        cur.execute(
            """
            INSERT INTO registre_hash (nom_fichier, hash, source, date_import)
            VALUES (%s, %s, %s, NOW())
            RETURNING id;
            """,
            (nom_fichier, hash_valeur, source),
        )
        nouvel_id = cur.fetchone()["id"]
        connexion.commit()
        return nouvel_id


def verifier_hash(connexion, nom_fichier, hash_a_verifier):
    """Compare un hash fourni à la dernière empreinte enregistrée pour ce fichier.
    Retourne True si la donnée est intègre (hash identique), False sinon.
    """
    with connexion.cursor() as cur:
        cur.execute(
            """
            SELECT hash FROM registre_hash
            WHERE nom_fichier = %s
            ORDER BY date_import DESC
            LIMIT 1;
            """,
            (nom_fichier,),
        )
        ligne = cur.fetchone()
        if ligne is None:
            return None  # fichier jamais enregistré
        return ligne["hash"] == hash_a_verifier
