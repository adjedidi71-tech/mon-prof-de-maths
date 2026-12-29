"""MathiCap - lecture et évaluation des saisies de réponses (lot 4, 2/12/2026).

Source unique de vérité pour les exercices principaux, les exercices
similaires et le premier résultat du diagnostic : aucune autre partie de
l'application ne doit convertir elle-même une saisie en nombre.

Saisies numériques acceptées :
- espaces ordinaires, insécables ou fines entre groupes de trois chiffres
  (« 1 000 », « 12 500,5 ») ;
- virgule ou point décimal (« 12,9 », « 12.90 ») ; un point suivi d'exactement
  trois chiffres (« 1.000 », « 7.160 ») est AMBIGU (mille ou décimal ?) et refusé ;
- signe moins ou plus en tête (« -4 », « −4,5 », et « –4 » que certains claviers
  écrivent avec un tiret long) ;
- nombre relatif entre parenthèses (« (−4) », « (+3,5) »), comme dans le cours ;
- l'unité attendue par le champ, avant ou sans espace (« 12,90 € », « 4,5km »),
  sous une forme admise par le dictionnaire commun `mathicap_unites`
  (singulier, pluriel, synonymes) ; l'unité reste facultative.

Une saisie illisible (« d », « 1.000 », « 12 km » quand des euros sont attendus) est
INVALIDE : elle n'est ni juste ni fausse, n'entre ni dans le score ni dans le
diagnostic, et l'élève est invité à la corriger avant toute vérification.
"""
import re

from mathicap_unites import unite_conforme

VIDES = ("", "Choisir...", "Choisir…")

# Statuts d'un champ évaluable.
JUSTE = True
FAUX = False
MANQUANT = None
INVALIDE = "invalide"
CHOIX_JUSTIFICATION = "choix_justification"

_ESPACES = str.maketrans({" ": " ", " ": " ", " ": " ", "\t": " "})
_NOMBRE = re.compile(
    r"(?P<signe>[-+−–]?)\s*"
    r"(?P<entier>\d{1,3}(?: \d{3})+|\d+)"
    r"(?:[.,](?P<decimales>\d+))?"
    r"\s*(?P<unite>[^\d\s.,+\-−–].*)?"
)
_ENTRE_PARENTHESES = re.compile(r"\(\s*([-+−–][^()]*)\)")
TOLERANCE = 1e-6

# Motifs d'une saisie invalide (message adapté, jamais de sanction).
FORMAT = "format"
AMBIGU = "ambigu"
MESSAGE_FORMAT = "Écris seulement un nombre, ou laisse la case vide."
UNITE = "unite"


def valeur_renseignee(valeur):
    return valeur is not None and str(valeur).strip() not in VIDES


def analyser_saisie(saisie, unite=None):
    """Retourne (statut, valeur, motif).

    statut : 'vide', 'valide' ou 'invalide' ; motif (si invalide) : FORMAT,
    AMBIGU (« 1.000 », « 7.160 » : point suivi d'exactement trois chiffres,
    lecture millier/décimal incertaine) ou UNITE (unité écrite non conforme
    au dictionnaire commun `mathicap_unites`).
    """
    if not valeur_renseignee(saisie):
        return "vide", None, None
    if isinstance(saisie, bool):
        return "invalide", None, FORMAT
    if isinstance(saisie, (int, float)):
        return "valide", float(saisie), None
    texte = str(saisie).translate(_ESPACES).strip()
    texte = _ENTRE_PARENTHESES.sub(r"\1", texte, count=1).strip()
    m = _NOMBRE.fullmatch(texte)
    if not m:
        return "invalide", None, FORMAT
    separateur = texte[m.end("entier")] if m["decimales"] else ""
    if (separateur == "." and len(m["decimales"]) == 3
            and " " not in m["entier"] and not m["entier"].startswith("0")):
        return "invalide", None, AMBIGU
    if m["unite"] and not unite_conforme(m["unite"], unite):
        return "invalide", None, UNITE
    nombre = float(m["entier"].replace(" ", "") + ("." + m["decimales"] if m["decimales"] else ""))
    return "valide", (-nombre if m["signe"] in ("-", "\u2212", "\u2013") else nombre), None


def lire_nombre(saisie, unite=None):
    """Retourne (statut, valeur) avec statut 'vide', 'valide' ou 'invalide'."""
    statut, valeur, _ = analyser_saisie(saisie, unite)
    return statut, valeur


def message_saisie_invalide(champ, motif=FORMAT):
    """Message court affiché sous « Vérifier mes réponses » (décision du 2/12/2026).

    Même texte pour l'exercice principal et l'exercice similaire. Une case
    vide reste « Réponse manquante » (autre message, inchangé).
    """
    unite = str(champ.get("unite") or "").strip()
    if motif == AMBIGU:
        return "Écris 1 000 pour mille, ou une virgule pour un décimal (7,16)."
    if motif == UNITE:
        if unite:
            return f"Unité attendue : « {unite} ». Ou écris seulement le nombre."
        return "Écris seulement un nombre, sans unité, ou laisse la case vide."
    return MESSAGE_FORMAT


def _nombre_correct(champ, saisie):
    statut, valeur = lire_nombre(saisie, champ.get("unite"))
    if statut != "valide":
        return statut
    try:
        return abs(valeur - float(champ["attendu"])) < TOLERANCE
    except (KeyError, TypeError, ValueError):
        return False


def statuts_champs(champs, saisies):
    """Statut de chaque champ évaluable, dans l'ordre : [(champ, statut)].

    Statuts : JUSTE, FAUX, MANQUANT, INVALIDE, CHOIX_JUSTIFICATION (bon choix
    d'offre mais calculs liés faux, incomplets ou illisibles : 0 point).
    """
    champs = [c for c in (champs or []) if isinstance(c, dict)]
    saisies = saisies if isinstance(saisies, dict) else {}
    par_id = {c.get("id"): c for c in champs if c.get("id")}
    resultat = []
    for champ in champs:
        if champ.get("type") == "texte_libre":
            continue
        saisie = saisies.get(champ.get("id"))
        if not valeur_renseignee(saisie):
            resultat.append((champ, MANQUANT))
            continue
        if champ.get("type") == "nombre":
            statut = _nombre_correct(champ, saisie)
            resultat.append((champ, INVALIDE if statut == "invalide" else bool(statut)))
            continue
        correcte = saisie == champ.get("attendu")
        if correcte and champ.get("type") == "choix":
            for dep in champ.get("dependances", []) or []:
                autre = par_id.get(dep)
                if autre and autre.get("type") == "nombre":
                    if _nombre_correct(autre, saisies.get(dep)) is not True:
                        correcte = CHOIX_JUSTIFICATION
                        break
        resultat.append((champ, correcte))
    return resultat


def saisies_invalides(champs, saisies):
    """[(champ, motif)] des saisies illisibles : elles bloquent la vérification."""
    saisies = saisies if isinstance(saisies, dict) else {}
    return [(champ, analyser_saisie(saisies.get(champ.get("id")), champ.get("unite"))[2])
            for champ, statut in statuts_champs(champs, saisies) if statut == INVALIDE]


def groupes_questions(champs):
    """Champs évaluables regroupés par question : [[champ], [quotient, reste], …].

    Deux cases jumelles (même clé `jumelle`, division euclidienne) forment UNE
    question (décision d'Amor du 2/12/2026). Tout autre champ est seul.
    """
    groupes, par_jumelle = [], {}
    for champ in champs or []:
        if not isinstance(champ, dict) or champ.get("type") == "texte_libre":
            continue
        cle = champ.get("jumelle")
        if cle and cle in par_jumelle:
            par_jumelle[cle].append(champ)
            continue
        groupe = [champ]
        groupes.append(groupe)
        if cle:
            par_jumelle[cle] = groupe
    return groupes


def statut_groupe(statuts):
    """Statut d'une question à partir de ceux de ses cases.

    Une case illisible bloque la question ; une case vide la rend
    « manquante » ; sinon la question est juste seulement si TOUTES ses
    cases sont justes.
    """
    if any(s == INVALIDE for s in statuts):
        return INVALIDE
    if any(s is MANQUANT for s in statuts):
        return MANQUANT
    return JUSTE if all(s is JUSTE for s in statuts) else FAUX


def statuts_questions(champs, saisies):
    """[(cases de la question, statut de la question)], dans l'ordre."""
    par_id = {id(c): s for c, s in statuts_champs(champs, saisies)}
    return [(groupe, statut_groupe([par_id[id(c)] for c in groupe]))
            for groupe in groupes_questions(champs) if all(id(c) in par_id for c in groupe)]


def bilan_champs(champs, saisies):
    """{'bonnes', 'total', 'complet', 'invalides'} ; None sans champ évaluable.

    Compté par question : deux cases jumelles valent une seule question.
    """
    statuts = statuts_champs(champs, saisies)
    if not statuts:
        return None
    questions = statuts_questions(champs, saisies)
    return {
        "bonnes": sum(1 for _, s in questions if s is JUSTE),
        "total": len(questions),
        "complet": all(s is not MANQUANT and s != INVALIDE for _, s in statuts),
        "invalides": [c for c, s in statuts if s == INVALIDE],
    }


# --- Règle antérieure au 2/12/2026, conservée pour relire les bilans
# historiques sans les recalculer (une lettre y comptait comme fausse). ---
def bilan_champs_historique(champs, saisies):
    champs = [c for c in (champs or []) if isinstance(c, dict) and c.get("type") != "texte_libre"]
    if not champs:
        return None
    saisies = saisies if isinstance(saisies, dict) else {}

    def nombre_ok(champ, valeur):
        try:
            return float(str(valeur).replace(",", ".")) == float(champ.get("attendu"))
        except (TypeError, ValueError):
            return False

    bonnes = 0
    for c in champs:
        valeur = saisies.get(c.get("id"))
        if not valeur_renseignee(valeur):
            continue
        if c.get("type") == "nombre":
            correcte = nombre_ok(c, valeur)
        elif c.get("type") == "choix":
            correcte = valeur == c.get("attendu")
            if correcte:
                for dep in c.get("dependances", []) or []:
                    autre = next((a for a in champs if a.get("id") == dep), None)
                    if autre and autre.get("type") == "nombre" and not nombre_ok(autre, saisies.get(dep)):
                        correcte = False
                        break
        else:
            correcte = valeur == c.get("attendu")
        bonnes += int(correcte)
    return {"bonnes": bonnes, "total": len(champs),
            "complet": all(valeur_renseignee(saisies.get(c.get("id"))) for c in champs),
            "invalides": []}
