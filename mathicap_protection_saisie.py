"""Protection des réponses enregistrées contre un effacement involontaire.

Constat du 20/12/2026 (appli de test) : toutes les cases d'une série se sont
vidées sans action de l'élève. La sauvegarde automatique champ par champ avait
reçu une valeur vide pour chaque case, probablement lors d'une reconnexion.

Règle validée par Amor (20/12/2026, protection a) : la sauvegarde
automatique ne remplace jamais une réponse enregistrée par un vide, sauf si
l'élève a lui-même effacé la case.

Mise en œuvre : un vidage n'est pas écrit tout de suite, il est mis en
attente. Au début de l'affichage suivant :
- un seul vidage en attente = l'élève a effacé une case : il est enregistré ;
- plusieurs vidages en même temps = ce n'est pas un geste de l'élève (il ne
  peut effacer qu'une case à la fois) : ils sont tous annulés et les cases
  retrouvent leur réponse enregistrée.
"""

VIDES_CHOIX = ("", "Choisir...")


def est_vide(valeur):
    return valeur is None or str(valeur).strip() in VIDES_CHOIX


def vidage_a_proteger(valeur_nouvelle, valeur_enregistree):
    """True si une réponse enregistrée non vide serait remplacée par un vide."""
    return est_vide(valeur_nouvelle) and not est_vide(valeur_enregistree)


def trier_vidages(en_attente):
    """Sépare les vidages à enregistrer et ceux à annuler.

    `en_attente` : liste de dictionnaires (un par case vidée pendant le même
    passage). Retourne (a_enregistrer, a_annuler).
    Une même case comptée deux fois ne compte qu'une fois.
    """
    uniques = {}
    for vidage in en_attente or []:
        if not isinstance(vidage, dict):
            continue
        cle = (vidage.get("code"), vidage.get("numero"), vidage.get("champ_id"))
        uniques.setdefault(cle, vidage)
    vidages = list(uniques.values())
    if len(vidages) == 1:
        return vidages, []
    return [], vidages
