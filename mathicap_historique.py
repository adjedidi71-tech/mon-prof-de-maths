"""MathiCap - rattachement des identifiants de modèles à leur niveau réel.

Fonctions pures, sans Streamlit ni Supabase, utilisées par `app.py` pour
construire l'historique des tirages du chapitre 1 (problèmes N7 à N9).

Le niveau d'un modèle n'est pas toujours celui de son préfixe : cinq modèles
ont été reclassés lors de la révision du chapitre 1 et gardent leur
identifiant historique, pour ne pas casser les séries enregistrées.
"""

# Niveau réel des modèles reclassés (banque validée, commit 9f6d812).
# Les autres modèles « Pn-Mxx » appartiennent au niveau n de leur préfixe.
NIVEAU_REEL_MODELES_RECLASSES = {
    "P9-M01": 8,
    "P9-M13": 8,
    "P8-M03": 9,
    "P8-M05": 9,
    "P8-M06": 9,
}


def id_modele_pour_niveau(ident, difficulte):
    """Identifiant à compter dans l'historique du niveau, sinon None.

    `difficulte` vaut 1, 2 ou 3 (N7, N8 ou N9). Les cinq anciens exemples
    statiques (« P7-01 »…) restent rattachés aux modèles actuels
    correspondants, comme avant.
    """
    if not isinstance(ident, str) or difficulte not in (1, 2, 3):
        return None
    niveau = 6 + difficulte
    if ident in NIVEAU_REEL_MODELES_RECLASSES:
        return ident if NIVEAU_REEL_MODELES_RECLASSES[ident] == niveau else None
    prefixe = f"P{niveau}-M"
    if ident.startswith(prefixe):
        return ident
    anciens = {1: 6, 2: 7, 3: 8, 4: 9, 5: 10} if difficulte == 1 else {i: i for i in range(1, 6)}
    if ident.startswith(f"P{niveau}-"):
        suffixe = ident[len(f"P{niveau}-"):]
        if suffixe.isdigit() and int(suffixe) in anciens:
            actuel = f"{prefixe}{anciens[int(suffixe)]:02d}"
            # Un alias ne doit pas réintroduire un modèle reclassé ailleurs.
            if NIVEAU_REEL_MODELES_RECLASSES.get(actuel, niveau) != niveau:
                return None
            return actuel
    return None


def dernier_niveau(series, chapitres):
    """Niveau (1 à 9) de la série la plus récente d'un chapitre ouvert, ou None.

    `series` : lignes « series_exercices », la plus récente en premier.
    """
    for serie in series or []:
        for exercice in (serie.get("exercices") or [])[:1]:
            niveau = exercice.get("mathicap_niveau")
            if (exercice.get("mathicap_chapitre") in chapitres
                    and type(niveau) is int and 1 <= niveau <= 9):
                return niveau
    return None
