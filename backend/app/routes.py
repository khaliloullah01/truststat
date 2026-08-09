from flask import Blueprint, jsonify, request

from app.db import get_connection
from app.indice import calculer_bornes, calculer_indice
from app.integrite import verifier_hash

api = Blueprint("api", __name__)


@api.get("/health")
def health():
    """Vérifie que l'API et la base de données répondent — utile pour debug Docker."""
    try:
        conn = get_connection()
        conn.close()
        return jsonify({"status": "ok", "db": "connected"})
    except Exception as e:
        return jsonify({"status": "error", "detail": str(e)}), 500


@api.get("/regions")
def liste_regions():
    """Retourne les 14 régions avec leur indice de vulnérabilité calculé,
    pour alimenter la carte Leaflet (Module 2 - géovisualisation)."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT r.id, r.nom, ST_AsGeoJSON(r.geom) AS geom,
                       i.distance_sante, i.mortalite,
                       i.acces_eau_electricite, i.densite
                FROM regions r
                JOIN indicateurs i ON i.region_id = r.id;
                """
            )
            lignes = cur.fetchall()

        if not lignes:
            return jsonify([])

        bornes = calculer_bornes(lignes)

        resultat = []
        for ligne in lignes:
            indice = calculer_indice(ligne, bornes)
            resultat.append({
                "id": ligne["id"],
                "nom": ligne["nom"],
                "geom": ligne["geom"],
                "indice_vulnerabilite": indice,
            })
        return jsonify(resultat)
    finally:
        conn.close()


@api.get("/regions/<int:region_id>")
def detail_region(region_id):
    """Détail d'une région : indicateurs bruts + indice, pour le tableau de bord
    affiché au clic sur la carte."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT r.id, r.nom,
                       i.distance_sante, i.mortalite,
                       i.acces_eau_electricite, i.densite
                FROM regions r
                JOIN indicateurs i ON i.region_id = r.id
                WHERE r.id = %s;
                """,
                (region_id,),
            )
            region = cur.fetchone()

            if region is None:
                return jsonify({"error": "Région introuvable"}), 404

            cur.execute(
                """
                SELECT distance_sante, mortalite, acces_eau_electricite, densite
                FROM indicateurs;
                """
            )
            toutes = cur.fetchall()

        bornes = calculer_bornes(toutes)
        indice = calculer_indice(region, bornes)

        return jsonify({**region, "indice_vulnerabilite": indice})
    finally:
        conn.close()


@api.post("/verify")
def verifier_integrite():
    """Module 3 — vérification publique de l'intégrité d'un jeu de données.
    Corps attendu : {"nom_fichier": "...", "hash": "..."}"""
    data = request.get_json(silent=True) or {}
    nom_fichier = data.get("nom_fichier")
    hash_fourni = data.get("hash")

    if not nom_fichier or not hash_fourni:
        return jsonify({"error": "nom_fichier et hash sont requis"}), 400

    conn = get_connection()
    try:
        resultat = verifier_hash(conn, nom_fichier, hash_fourni)
    finally:
        conn.close()

    if resultat is None:
        return jsonify({"statut": "inconnu", "message": "Aucune empreinte enregistrée pour ce fichier"}), 404

    return jsonify({
        "statut": "integre" if resultat else "altere",
        "nom_fichier": nom_fichier,
    })
