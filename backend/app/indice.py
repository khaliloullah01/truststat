"""
Module 1 — Moteur d'analyse des données ANSD.

Calcule l'indice composite de vulnérabilité sanitaire à partir de 4 variables :
- distance moyenne aux établissements de santé (plus haut = plus vulnérable)
- taux de mortalité maternelle et infantile (plus haut = plus vulnérable)
- accès à l'eau et à l'électricité (plus haut = MOINS vulnérable -> inversé)
- densité de population (plus haut = MOINS vulnérable en général -> inversé,
  à ajuster selon l'hypothèse retenue par l'équipe)

Chaque variable est ramenée entre 0 et 1 (normalisation min-max) avant d'être
combinée, pour que des unités différentes (km, %, hab/km²) soient comparables.
"""

# Poids de chaque variable dans le score final — modifiable selon la méthodologie
# retenue avec l'équipe (doivent sommer à 1).
POIDS = {
    "distance_sante": 0.30,
    "mortalite": 0.35,
    "acces_eau_electricite": 0.20,
    "densite": 0.15,
}


def normaliser(valeur, minimum, maximum):
    """Ramène une valeur entre 0 et 1. Retourne 0.5 si min == max (évite une division par zéro)."""
    if maximum == minimum:
        return 0.5
    return (valeur - minimum) / (maximum - minimum)


def calculer_indice(region_data, bornes):
    """
    region_data : dict avec les 4 variables brutes pour une région.
    bornes : dict {variable: (min, max)} calculé sur l'ensemble des régions,
             pour normaliser chaque valeur relativement aux autres régions.

    Retourne un score entre 0 (faible vulnérabilité) et 100 (forte vulnérabilité).
    """
    distance_norm = normaliser(region_data["distance_sante"], *bornes["distance_sante"])
    mortalite_norm = normaliser(region_data["mortalite"], *bornes["mortalite"])

    # Accès eau/électricité : une valeur haute = bon accès = MOINS vulnérable,
    # donc on inverse (1 - x) pour que "haut" contribue à un indice élevé de vulnérabilité.
    acces_norm = 1 - normaliser(region_data["acces_eau_electricite"], *bornes["acces_eau_electricite"])

    densite_norm = normaliser(region_data["densite"], *bornes["densite"])

    score = (
        POIDS["distance_sante"] * distance_norm
        + POIDS["mortalite"] * mortalite_norm
        + POIDS["acces_eau_electricite"] * acces_norm
        + POIDS["densite"] * densite_norm
    )

    return round(score * 100, 2)


def calculer_bornes(toutes_les_regions):
    """Calcule (min, max) pour chaque variable sur l'ensemble des régions.
    À appeler une fois sur toutes les régions avant de calculer l'indice de chacune.
    """
    variables = ["distance_sante", "mortalite", "acces_eau_electricite", "densite"]
    bornes = {}
    for var in variables:
        valeurs = [r[var] for r in toutes_les_regions]
        bornes[var] = (min(valeurs), max(valeurs))
    return bornes
