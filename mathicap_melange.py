"""Exercices mélangés, niveaux 1 à 5 (validé par Amor le 23/12/2026).

Chaque exercice de série contient 4 questions de 4 notions différentes :
opérations (compétences) en N1-N2, sous-chapitres (parties) en N3-N5. Les
notions passent à tour de rôle : une notion ne revient qu'une fois toutes les
autres passées, d'après l'historique de l'élève (comptes par question).

Les questions sont prises dans les modèles existants (aucun nouvel exercice),
avec le même assemblage que le Défi de passage. Chaque case garde sa notion
pour le diagnostic. Les exercices ciblés, l'exercice similaire d'une notion
et l'entraînement après un Défi restent sur une seule notion.
"""

import random
import re

import banque_n1_n6 as b
import mathicap_chapitres as chapitres
import mathicap_defi as d

CHAPITRE = chapitres.CHAPITRE_1

NIVEAUX = (1, 2, 3, 4, 5)
MARQUEUR = "mathicap_melange_v1"
PARTIE_MELANGE = "Exercice mélangé"
QUESTIONS_PAR_EXERCICE = 4


def est_melange(exercice):
    return isinstance(exercice, dict) and isinstance(exercice.get(MARQUEUR), dict)


def notions_du_niveau(niveau, chapitre=CHAPITRE):
    """[(nom affiché, clé de génération)] dans l'ordre du cours."""
    ch = chapitres.CHAPITRES[chapitre]
    if niveau in (1, 2):
        return [(f["libelle"], code) for code, f in ch.competences[niveau].items()]
    return [(p, p) for p in ch.parties]


def _fabrique(niveau, cle, sac, chapitre):
    ch = chapitres.CHAPITRES[chapitre]
    if niveau in (1, 2):
        return lambda: ch.generer_competence(niveau, cle, sac)
    return lambda: ch.generer(cle, niveau, sac)


def _partie_de(niveau, cle):
    return chapitres.competence(cle)["partie"] if niveau in (1, 2) else cle


# Styles des questions N3-N5 (Amor, 17-18/12/2026) : comme un exercice
# classique, 1 question à trou par exercice, et en N4-N5 1 question
# « erreur à corriger » ou « comparer » ; le reste en « Calcule ».
def style_question(question):
    gabarit = str((question[2][0] if question[2] else {}).get("gabarit", ""))
    if re.search(r"-T\d*$", gabarit):
        return "trou"
    if gabarit.endswith(("-B", "-C")):
        return "autre"
    return "calcul"


def plan_styles(niveau, noms, chapitre=CHAPITRE):
    """Style voulu pour chaque question (même ordre que `noms`) ; une partie
    « sans styles » (division euclidienne) reste en « calcul » : ses modèles
    n'ont ni question à trou ni autre style. Liste vide en N1-N2."""
    if niveau < 3:
        return []
    voulus = ["trou"] + (["autre"] if niveau >= 4 else [])
    sans = chapitres.CHAPITRES[chapitre].sans_styles
    rangs = [i for i, n in enumerate(noms) if n not in sans]
    random.shuffle(rangs)
    plan = ["calcul"] * len(noms)
    for rang, style in zip(rangs, voulus):
        plan[rang] = style
    return plan


def _choisir_style(fabrique, vues, partie, style, essais=30):
    for _ in range(essais):
        questions = d._questions(fabrique()) or []
        bonnes = [q for q in questions if q[0] not in vues
                  and style_question(q) == style]
        if bonnes:
            q = random.choice(bonnes)
            vues.add(q[0])
            return [(q, partie)]
    return None


def exercice_sur(niveau, noms, sac=None, deja_vues=None, chapitre=CHAPITRE):
    """Un exercice mélangé sur les notions `noms` (une question chacune)."""
    if niveau not in NIVEAUX:
        return None
    sac = {} if sac is None else sac
    vues = deja_vues if deja_vues is not None else set()
    cles = dict(notions_du_niveau(niveau, chapitre))
    morceaux = []
    plan = plan_styles(niveau, noms, chapitre)
    for rang, nom in enumerate(noms):
        cle = cles.get(nom)
        if cle is None:
            return None
        fabrique = _fabrique(niveau, cle, sac, chapitre)
        choix = None
        if plan:
            choix = _choisir_style(fabrique, vues, _partie_de(niveau, cle), plan[rang])
        if choix is None:
            choix = d._choisir(fabrique, 1, vues, _partie_de(niveau, cle))
        if choix is None:
            return None
        morceaux += choix
    consigne = d.CONSIGNES.get(niveau, d.CONSIGNE_N3_N5)
    exercice = d.assembler(morceaux, consigne, niveau, chapitre)
    exercice.update({
        "id": f"MEL-N{niveau}",
        "mathicap_partie": PARTIE_MELANGE,
        MARQUEUR: {"version": 1, "niveau": niveau, "notions": list(noms)},
    })
    return exercice


def ordre_tour_de_role(niveau, comptes=None, chapitre=CHAPITRE):
    """Notions du niveau, les moins travaillées d'abord (tirage au hasard
    entre notions également travaillées)."""
    noms = [nom for nom, _ in notions_du_niveau(niveau, chapitre)]
    comptes = comptes or {}
    random.shuffle(noms)
    return sorted(noms, key=lambda n: comptes.get(n, 0))


def generer_serie(niveau, nombre, sac=None, comptes=None, deja_vues=None,
                  chapitre=CHAPITRE):
    """`nombre` exercices mélangés de 4 notions différentes, à tour de rôle."""
    if niveau not in NIVEAUX:
        return []
    vues = set(deja_vues or ())
    file = ordre_tour_de_role(niveau, comptes, chapitre)
    tous = [nom for nom, _ in notions_du_niveau(niveau, chapitre)]
    exercices = []
    for _ in range(nombre):
        choisies = []
        while len(choisies) < QUESTIONS_PAR_EXERCICE:
            if not file:
                # Nouveau tour : toutes les notions repassent, au hasard,
                # sans répéter une notion déjà dans cet exercice en tête.
                file = random.sample(tous, len(tous))
                file.sort(key=lambda n: n in choisies)
            nom = file.pop(0)
            if nom not in choisies:
                choisies.append(nom)
        exercice = exercice_sur(niveau, choisies, sac, vues, chapitre)
        if exercice is None:
            return []
        exercices.append(exercice)
    return exercices


def compter_notions(exercices, niveau, chapitre=CHAPITRE):
    """{notion: questions déjà tirées} pour les exercices d'un niveau du chapitre.

    Compte question par question (exercices mélangés, Défis) et exercice
    par exercice pour les anciens exercices à une seule notion.
    """
    comptes = {}
    libelles = {cle: nom for nom, cle in notions_du_niveau(niveau, chapitre)} if niveau in (1, 2) else {}
    for ex in exercices or []:
        if not isinstance(ex, dict) or ex.get("mathicap_niveau") != niveau:
            continue
        champs = [c for c in ex.get("champs_reponse") or [] if isinstance(c, dict)]
        par_question = {}
        for c in champs:
            q = c.get("question")
            if q is None or q in par_question:
                continue
            nom = (libelles.get(c.get("competence")) if niveau in (1, 2)
                   else c.get("mathicap_partie"))
            par_question[q] = nom
        if est_melange(ex) or d.est_defi(ex):
            for nom in par_question.values():
                if nom:
                    comptes[nom] = comptes.get(nom, 0) + 1
        else:
            nom = (libelles.get(ex.get("mathicap_competence")) if niveau in (1, 2)
                   else ex.get("mathicap_partie"))
            if nom:
                comptes[nom] = comptes.get(nom, 0) + max(1, len(par_question))
    return comptes


def exercices_cibles(niveau, notions, nombre=3, sac=None, deja_vues=None,
                     chapitre=CHAPITRE):
    """Exercices ciblés N1-N5 (demande d'Amor du 23/12/2026, remplace le
    mono-notion) : exercices mélangés dont les questions portent seulement
    sur les notions à retravailler, à tour de rôle. Avec moins de 4 notions,
    une notion revient dans le même exercice ; avec une seule, l'exercice
    porte sur elle seule. [] si une notion est inconnue."""
    connues = dict(notions_du_niveau(niveau, chapitre)) if niveau in NIVEAUX else {}
    notions = [n for n in dict.fromkeys(notions or []) if n in connues]
    if not notions:
        return []
    vues = set(deja_vues or ())
    sac = {} if sac is None else sac
    file = []
    exercices = []
    for _ in range(nombre):
        noms = []
        while len(noms) < QUESTIONS_PAR_EXERCICE:
            if not file:
                file = random.sample(notions, len(notions))
                file.sort(key=lambda n: n in noms)
            nom = file.pop(0)
            if (nom in noms and len(notions) >= QUESTIONS_PAR_EXERCICE
                    and any(n not in noms for n in file)):
                file.append(nom)  # 4 notions ou plus : jamais deux fois
                continue
            noms.append(nom)
        exercice = exercice_sur(niveau, noms, sac, vues, chapitre)
        if exercice is None:
            return []
        exercice[MARQUEUR]["cible"] = True
        exercices.append(exercice)
    return exercices


def exercice_mono(niveau, nom, sac=None, deja_vues=None, chapitre=CHAPITRE):
    """Exercice classique sur UNE notion (exercices ciblés depuis un exercice
    mélangé), ou None."""
    cle = dict(notions_du_niveau(niveau, chapitre)).get(nom)
    if cle is None:
        return None
    vues = set(deja_vues or ())
    fabrique = _fabrique(niveau, cle, sac if sac is not None else {}, chapitre)
    exercice = b.sans_repetition(fabrique, vues)
    if isinstance(exercice, dict) and niveau >= 3:
        exercice.setdefault("mathicap_partie", nom)
    return exercice
