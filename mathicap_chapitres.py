"""Fiche d'identité de chaque chapitre (lot technique « plusieurs chapitres »).

Une seule source pour ce qui change d'un chapitre à l'autre : parties,
compétences N1-N2, générateurs, cours, évaluation. Les autres modules
(mélange, Défi, conseil, bilan, évaluation, cours, QCM, fiche) la lisent avec
le nom du chapitre, tel qu'il est enregistré dans les séries.

Ajouter un chapitre = ajouter sa fiche dans `CHAPITRES`, avec `a_l_essai=True`
tant qu'Amor ne l'a pas validé : il n'est alors ouvert que dans l'application
de test. Un chapitre sans fiche est annoncé « Bientôt ».
Ce module ne dépend pas de Streamlit.
"""

from dataclasses import dataclass
from typing import Callable, Mapping
from urllib.parse import urlsplit

import banque_n1_competences as _b1
import banque_n1_n6 as _b
import banque_n2_competences as _b2

HOTE_DE_TEST = "mathicap-test"


@dataclass(frozen=True)
class PlanEvaluation:
    """12 calculs [(partie, niveaux)], puis `problemes` problèmes N6."""
    calculs: tuple
    problemes: int = 2


@dataclass(frozen=True)
class Chapitre:
    nom: str        # « 1. Opérations », comme dans le catalogue et les séries
    parties: tuple  # sous-chapitres, dans l'ordre du cours
    # {1: {code: {"libelle", "partie"}}, 2: {...}} ; un code n'existe que dans
    # un seul chapitre, et son suffixe est commun aux niveaux 1 et 2.
    competences: Mapping
    generer_competence: Callable  # (niveau 1 ou 2, code, sac) -> exercice
    generer: Callable             # (partie, niveau 1 à 6, sac) -> exercice
    # Partie -> notion du cours et de la fiche de révision ; vide = pas de cours.
    cours: Mapping
    melange_qcm: str = ""         # identifiant du QCM sur tout le chapitre
    evaluation: PlanEvaluation | None = None
    niveaux: tuple = tuple(range(1, 10))  # niveaux dont les exercices existent
    sans_styles: tuple = ()       # parties sans question à trou ni erreur
    mot_competence: str = "opération"  # nom féminin utilisé dans les conseils
    questions_defi_par_partie: int = 2
    a_l_essai: bool = False

    @property
    def numero(self):
        return int(self.nom.split(".", 1)[0])

    @property
    def titre(self):
        return self.nom.split(". ", 1)[1]


CHAPITRE_1 = "1. Opérations"
_DECIMAUX = "Addition, soustraction et multiplication de nombres décimaux"
_EUCLIDIENNE = "Division euclidienne, multiples et diviseurs"
_DIVISION = "Division par un nombre décimal"
_PRIORITES = "Priorités opératoires"
_DISTRIBUTIVITE = "Distributivité simple"

CHAPITRES = {
    CHAPITRE_1: Chapitre(
        nom=CHAPITRE_1,
        parties=(_DECIMAUX, _EUCLIDIENNE, _DIVISION, _PRIORITES, _DISTRIBUTIVITE),
        competences={1: _b1.COMPETENCES_N1, 2: _b2.COMPETENCES_N2},
        generer_competence=lambda niveau, code, sac: (
            _b1 if niveau == 1 else _b2).generer_competence(code, sac),
        generer=lambda partie, niveau, sac: _b.generer(partie, niveau, sac),
        cours={
            _DECIMAUX: "decimaux", _EUCLIDIENNE: "euclidienne",
            _DIVISION: "division_decimale", _PRIORITES: "priorites",
            _DISTRIBUTIVITE: "distributivite",
        },
        melange_qcm="melange",
        evaluation=PlanEvaluation(calculs=(
            (_DECIMAUX, (2, 3, 4)),
            (_EUCLIDIENNE, (3, 4)),
            (_DIVISION, (3, 4)),
            (_PRIORITES, (2, 3, 5)),
            (_DISTRIBUTIVITE, (3, 5)),
        )),
        sans_styles=(_EUCLIDIENNE,),
    ),
}


def application_de_test(url):
    """L'application de test d'Amor est reconnue à son adresse."""
    return (urlsplit(url or "").hostname or "").startswith(HOTE_DE_TEST)


def chapitres_ouverts(url=None):
    """Noms des chapitres proposés aux élèves, plus ceux à l'essai dans
    l'application de test."""
    essai = application_de_test(url)
    return tuple(nom for nom, c in CHAPITRES.items() if essai or not c.a_l_essai)


def competence(code):
    """{"libelle", "partie"} d'un code de compétence N1-N2, ou None."""
    for chapitre in CHAPITRES.values():
        for repertoire in chapitre.competences.values():
            if isinstance(code, str) and code in repertoire:
                return repertoire[code]
    return None


def chapitre_du_cours(notion):
    """Chapitre d'une notion du cours ou d'un QCM de chapitre, ou None."""
    for nom, chapitre in CHAPITRES.items():
        if notion and (notion == chapitre.melange_qcm or notion in chapitre.cours.values()):
            return nom
    return None
