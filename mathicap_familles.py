"""MathiCap - familles de raisonnement des modèles (lot C, validé le 2/12/2026).

Chaque modèle appartient à UNE famille : celle du raisonnement qui fait sa
difficulté principale. Le sélecteur s'en sert pour varier les séries : au plus
`PLAFOND_PAR_FAMILLE` exercices d'une même famille dans une série (donc au
moins 3 familles dans une série de 5). Les énoncés, les réponses et les
catégories du diagnostic (Q, B, C, D, L, R) ne dépendent pas de ce classement.

Ajustement validé par Amor : tout exercice dont la démarche est « arrondir au
lot (ou au véhicule) supérieur, puis comparer les offres A et B » appartient à
F3, pour que la règle limite vraiment cette démarche à 2 par série.

Pour un nouveau chapitre : classer chaque nouveau modèle ici (test obligatoire).
"""

PLAFOND_PAR_FAMILLE = 2

FAMILLES = {
    "F1": ("Bilan d'une quantité",
           "Suivre une quantité à travers des ajouts et des retraits, puis dire "
           "ce qui reste ou ce qui manque, sans choix d'offre ni groupement décisif."),
    "F2": ("Budget et bénéfice",
           "Recettes moins dépenses dans une situation d'argent réel, puis "
           "comparer à un objectif, à une réserve, ou partager le bénéfice."),
    "F3": ("Comparaison d'offres",
           "Calculer le coût de deux ou trois offres exclusives (tarifs, ou lots "
           "et véhicules entiers arrondis au supérieur), choisir la meilleure et "
           "chiffrer l'écart, sans mélanger les offres."),
    "F4": ("Contenants entiers",
           "Division euclidienne pour une seule offre : nombre de paquets, cars, "
           "rouleaux ou boîtes entiers, arrondi au supérieur, sens du quotient et du reste."),
    "F5": ("Temps, distances et rythmes",
           "Durées avec pauses, distances, échelles de carte, consommation ou "
           "production à un rythme (par jour, par minute)."),
    "F6": ("Ressource limitante",
           "Plusieurs ressources nécessaires à un même objet : trouver celle qui "
           "limite le nombre d'objets complets, puis ce qui manque."),
    "F7": ("Optimisation combinée",
           "Mélanger deux offres ou respecter plusieurs contraintes à la fois "
           "pour trouver le coût minimal ou le meilleur score."),
    "F8": ("Rencontres et séries",
           "Dénombrer les rencontres « chacun contre chacun », puis les répartir "
           "en séries sur plusieurs terrains."),
}

_CLASSEMENT = {
    "F1": ("P7-M03", "P7-M07", "P7-M08", "P7-M09", "P7-M10", "P7-M11",
           "P8-M26", "P9-M05"),
    "F2": ("P7-M06", "P7-M20", "P8-M01",
           "P8-M05", "P8-M06", "P9-M02", "P9-M06", "P9-M12"),
    "F3": ("P7-M04", "P7-M19",
           "P8-M04", "P8-M10", "P8-M12", "P8-M14", "P8-M16", "P8-M19", "P8-M20",
           "P8-M23", "P8-M25", "P9-M01",
           "P8-M03", "P9-M03", "P9-M07", "P9-M08", "P9-M10", "P9-M24"),
    "F4": ("P7-M01", "P7-M02", "P7-M12", "P7-M14", "P7-M16", "P7-M18", "P7-M23",
           "P7-M24", "P7-M26",
           "P8-M02", "P8-M09", "P8-M11", "P8-M13", "P8-M17",
           "P9-M04"),
    "F5": ("P7-M05", "P7-M15", "P7-M21", "P7-M22", "P7-M25",
           "P8-M07", "P8-M08", "P8-M18", "P8-M22"),
    "F6": ("P7-M13", "P8-M15", "P9-M13", "P9-M09"),
    "F7": ("P9-M11", "P9-M15", "P9-M16", "P9-M17", "P9-M18", "P9-M19", "P9-M20",
           "P9-M21", "P9-M22", "P9-M23", "P9-M25"),
    "F8": ("P7-M17", "P8-M24", "P9-M14"),
}

FAMILLE_PAR_MODELE = {}
for _famille, _modeles in _CLASSEMENT.items():
    for _modele in _modeles:
        assert _modele not in FAMILLE_PAR_MODELE, _modele
        FAMILLE_PAR_MODELE[_modele] = _famille


def famille(modele_id):
    """Famille d'un modèle, ou None pour un modèle non classé (anciens P7-01…)."""
    return FAMILLE_PAR_MODELE.get(modele_id)


def choisir_varie(candidats, nombre, plafond=PLAFOND_PAR_FAMILLE,
                  cle=lambda ex: ex.get("id"), recents=()):
    """Prend `nombre` éléments dans l'ordre de priorité de `candidats`.

    Un candidat est passé tant que sa famille compte déjà `plafond` éléments.
    L'historique reste prioritaire (« lorsque cela est possible sans
    compromettre l'historique ») : un modèle non récent écarté par le plafond
    passe avant tout modèle de `recents` (vus dans les dernières séries).
    L'ordre de priorité est respecté à l'intérieur de chaque famille. Un
    modèle non classé n'est pas plafonné.
    """
    recents = set(recents)
    anciens = [c for c in candidats if cle(c) not in recents]
    nouveaux_recents = [c for c in candidats if cle(c) in recents]
    choisis, compte = [], {}

    def prendre(groupe, plafonne):
        reste = []
        for candidat in groupe:
            if len(choisis) == nombre:
                reste.append(candidat)
                continue
            f = famille(cle(candidat))
            if plafonne and f is not None and compte.get(f, 0) >= plafond:
                reste.append(candidat)
                continue
            choisis.append(candidat)
            if f is not None:
                compte[f] = compte.get(f, 0) + 1
        return reste

    for groupe in (anciens, nouveaux_recents):
        ecartes = prendre(groupe, plafonne=True)
        prendre(ecartes, plafonne=False)
    return choisis
