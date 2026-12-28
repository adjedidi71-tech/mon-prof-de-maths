"""Évaluation chronométrée du chapitre 1 : tirage, temps et notation.

Règles validées par Amor le 27/12/2026 : 30 minutes, 20 questions d'un point
(12 calculs de niveaux 2 à 5, puis 2 problèmes de niveau 6 à 4 questions),
prises dans les exercices déjà validés. Une case vide compte zéro. Pas de
correction avant la fin. Le résultat ne change pas le conseil de niveau.

Ce module ne dépend ni de Streamlit ni de Supabase (voir
mathicap_evaluation_page.py). L'évaluation est une ligne de la table
`series_exercices`, reconnue par un marqueur dans `reponses` : aucune table à
créer. Toute lecture des séries d'exercices doit l'exclure avec
`.is_(SANS_EVALUATION, "null")`.
"""

import random
import re
import secrets
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import banque_n1_n6 as banque
import mathicap_defi as defi
from mathicap_adaptatif import PARTIES_CHAPITRE_1
from mathicap_saisie import INVALIDE, JUSTE, MANQUANT, statuts_questions

DUREE_MINUTES = 30
# Marge pour l'envoi des dernières réponses quand le temps se termine.
MARGE_SECONDES = 15
NB_QUESTIONS = 20
PAR_JOUR = 1
# Mise en service de la limite : les essais plus anciens ne comptent pas.
LIMITE_DEPUIS = datetime(2026, 12, 28, 15, 30, tzinfo=timezone.utc)
MARQUEUR = "mathicap_evaluation_v1"
RENDUE = "mathicap_evaluation_rendue_v1"
SANS_EVALUATION = f"reponses->>{MARQUEUR}"
NON_RENDUE = f"reponses->>{RENDUE}"
PROBLEMES = "Problèmes"

DECIMAUX, EUCLIDIENNE, DIVISION, PRIORITES, DISTRIBUTIVITE = PARTIES_CHAPITRE_1
# Niveau de chaque calcul, du plus simple au plus difficile dans la notion.
PLAN_CALCULS = (
    (DECIMAUX, (2, 3, 4)),
    (EUCLIDIENNE, (3, 4)),
    (DIVISION, (3, 4)),
    (PRIORITES, (2, 3, 5)),
    (DISTRIBUTIVITE, (3, 5)),
)
NB_PROBLEMES = 2
# Notion du cours et de la fiche à revoir pour chaque partie.
COURS_DE_LA_PARTIE = {
    DECIMAUX: "decimaux", EUCLIDIENNE: "euclidienne", DIVISION: "division_decimale",
    PRIORITES: "priorites", DISTRIBUTIVITE: "distributivite",
}
_LIGNE_NUMEROTEE = re.compile(r"^\s*(\d+)\.\s+(.*)$")


# --- Tirage -----------------------------------------------------------------
def _calculs(deja_vues):
    morceaux = []
    for partie, niveaux in PLAN_CALCULS:
        for niveau in niveaux:
            def fabrique(p=partie, n=niveau):
                return banque.generer(p, n, {})
            choix = (defi._choisir(fabrique, 1, deja_vues, partie)
                     # Toutes les valeurs déjà posées : mieux vaut en revoir une.
                     or defi._choisir(fabrique, 1, set(), partie))
            if choix is None:
                return None
            morceaux += choix
    return morceaux


def composer(deja_vues=None):
    """[calculs, problème, problème] prêts à enregistrer, ou None."""
    vues = set(deja_vues or ())
    morceaux = _calculs(vues)
    if morceaux is None:
        return None
    calculs = defi.assembler(morceaux, defi.CONSIGNE_N3_N5, None)
    calculs["mathicap_partie"] = "Évaluation"
    calculs["id"] = "EVAL-CALCULS"
    problemes = [
        banque.sans_repetition(lambda p=partie: banque.generer(p, 6, {}), vues)
        for partie in random.sample(PARTIES_CHAPITRE_1, NB_PROBLEMES)
    ]
    return [calculs, *problemes]


def questions(exercices):
    """Questions dans l'ordre, numérotées de 1 à 20 :
    {numero, exercice (« 1 »…), partie, contexte, enonce, champs, correction}.
    `contexte` est l'énoncé commun, donné avec la première question du problème.
    """
    sortie = []
    for rang, exercice in enumerate(exercices, 1):
        contexte, lignes = [], {}
        for ligne in str(exercice.get("enonce", "")).split("\n"):
            trouve = _LIGNE_NUMEROTEE.match(ligne)
            if trouve:
                lignes[int(trouve[1])] = trouve[2].strip()
            elif ligne.strip():
                contexte.append(ligne.strip())
        # Une correction peut tenir sur plusieurs lignes.
        morceaux = re.split(r"(?m)^\s*(\d+)\.\s+", str(exercice.get("correction", "")))
        corrections = {int(n): texte.strip() for n, texte in zip(morceaux[1::2], morceaux[2::2])}
        for numero in sorted(lignes):
            champs = [c for c in exercice["champs_reponse"] if c.get("question") == numero]
            sortie.append({
                "numero": len(sortie) + 1,
                "exercice": str(rang),
                "partie": champs[0].get("mathicap_partie") if rang == 1 else PROBLEMES,
                "contexte": contexte if rang > 1 and numero == min(lignes) else [],
                "enonce": lignes[numero],
                "champs": champs,
                "correction": corrections.get(numero, ""),
            })
    return sortie


def nouveau_code():
    """Code de 16 caractères, comme les séries (colonne obligatoire)."""
    return secrets.token_hex(8).upper()


# --- Temps ------------------------------------------------------------------
def nouvelles_reponses(maintenant=None):
    """Contenu initial de `reponses` : l'heure de fin est fixée par le serveur."""
    debut = maintenant or datetime.now(timezone.utc)
    return {MARQUEUR: {"debut": debut.isoformat(),
                       "fin": (debut + timedelta(minutes=DUREE_MINUTES)).isoformat()}}


def est_evaluation(reponses):
    return isinstance(reponses, dict) and isinstance(reponses.get(MARQUEUR), dict)


def est_rendue(reponses):
    return bool(reponses.get(RENDUE))


def est_supprimee(reponses):
    return est_rendue(reponses) and bool(reponses[RENDUE].get("supprimee"))


def trace_supprimee(reponses):
    """Ce qui reste d'une évaluation supprimée le jour même : ses heures, sans
    exercice, réponse ni note. Sans cette trace, supprimer rendrait un essai."""
    return {MARQUEUR: reponses[MARQUEUR], RENDUE: {"supprimee": True}}


def _jour(moment):
    return moment.astimezone(ZoneInfo("Europe/Paris")).date()


def est_du_jour(reponses, maintenant=None):
    debut = datetime.fromisoformat(reponses[MARQUEUR]["debut"])
    return _jour(debut) == _jour(maintenant or datetime.now(timezone.utc))


def essai_disponible(liste_reponses, maintenant=None):
    """`liste_reponses` : celles de toutes les évaluations, supprimées comprises."""
    essais = sum(
        est_du_jour(r, maintenant)
        and datetime.fromisoformat(r[MARQUEUR]["debut"]) >= LIMITE_DEPUIS
        for r in liste_reponses)
    return essais < PAR_JOUR


def secondes_restantes(reponses, maintenant=None):
    fin = datetime.fromisoformat(reponses[MARQUEUR]["fin"])
    return (fin - (maintenant or datetime.now(timezone.utc))).total_seconds()


# --- Notation ---------------------------------------------------------------
def saisies_de(reponses, exercice):
    saisies = reponses.get(exercice)
    return saisies if isinstance(saisies, dict) else {}


def corriger(exercices, reponses):
    """[(question, statut)] ; statut de mathicap_saisie (JUSTE, FAUX…)."""
    return [
        (q, statuts_questions(q["champs"], saisies_de(reponses, q["exercice"]))[0][1])
        for q in questions(exercices)
    ]


def questions_a_signaler(exercices, reponses):
    """(numéros sans réponse complète, numéros illisibles) avant de rendre."""
    corrigees = corriger(exercices, reponses)
    return ([q["numero"] for q, s in corrigees if s is MANQUANT],
            [q["numero"] for q, s in corrigees if s == INVALIDE])


def bilan(exercices, reponses, maintenant=None):
    """Note sur 20, points par notion et temps utilisé, figés à la remise."""
    points = {}
    for question, statut in corriger(exercices, reponses):
        compte = points.setdefault(question["partie"], [0, 0])
        compte[0] += statut is JUSTE
        compte[1] += 1
    # Une liste : la base ne garde pas l'ordre des clés d'un objet.
    par_partie = [[partie, bonnes, total] for partie, (bonnes, total) in points.items()]
    debut = datetime.fromisoformat(reponses[MARQUEUR]["debut"])
    duree = ((maintenant or datetime.now(timezone.utc)) - debut).total_seconds()
    return {
        "note": sum(p[1] for p in par_partie),
        "total": sum(p[2] for p in par_partie),
        "par_partie": par_partie,
        "secondes": int(max(0, min(duree, DUREE_MINUTES * 60))),
    }


def duree_fr(secondes):
    minutes, reste = divmod(int(secondes), 60)
    if not minutes:
        return f"{reste} s"
    return f"{minutes} min" + (f" {reste:02d} s" if reste else "")
