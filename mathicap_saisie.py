"""MathiCap - lecture et évaluation des saisies de réponses (lot 4, 2/12/2026).

Source unique de vérité pour les exercices principaux, les exercices
similaires et le premier résultat du diagnostic : aucune autre partie de
l'application ne doit convertir elle-même une saisie en nombre.

Saisies numériques acceptées :
- espaces ordinaires, insécables ou fines entre groupes de trois chiffres
  (« 1 000 », « 12 500,5 ») ;
- virgule ou point décimal (« 12,9 », « 12.90 ») ;
- signe moins ou plus en tête (« -4 », « −4,5 »), pour les futurs chapitres ;
- l'unité attendue par le champ, avant ou sans espace (« 12,90 € », « 4,5km »),
  avec ses formes usuelles (euros, minutes, litres, singulier/pluriel).

Une saisie illisible (« d », « 12 km » quand des euros sont attendus) est
INVALIDE : elle n'est ni juste ni fausse, n'entre ni dans le score ni dans le
diagnostic, et l'élève est invité à la corriger avant toute vérification.
"""
import re
import unicodedata

VIDES = ("", "Choisir...", "Choisir…")

# Statuts d'un champ évaluable.
JUSTE = True
FAUX = False
MANQUANT = None
INVALIDE = "invalide"
CHOIX_JUSTIFICATION = "choix_justification"

_ESPACES = str.maketrans({" ": " ", " ": " ", " ": " ", "\t": " "})
_NOMBRE = re.compile(
    r"(?P<signe>[-+−]?)\s*"
    r"(?P<entier>\d{1,3}(?: \d{3})+|\d+)"
    r"(?:[.,](?P<decimales>\d+))?"
    r"\s*(?P<unite>[^\d\s.,+\-−].*)?"
)
_SYNONYMES = (
    {"€", "euro", "euros", "eur"},
    {"min", "mn", "minute", "minutes"},
    {"l", "litre", "litres"},
    {"cl", "centilitre", "centilitres"},
    {"km", "kilometre", "kilometres"},
    {"cm", "centimetre", "centimetres"},
    {"m", "metre", "metres"},
    {"m²", "m2", "metre carre", "metres carres"},
    {"kg", "kilogramme", "kilogrammes"},
    {"g", "gramme", "grammes"},
    {"h", "heure", "heures"},
)
TOLERANCE = 1e-6


def valeur_renseignee(valeur):
    return valeur is not None and str(valeur).strip() not in VIDES


def _forme(texte):
    """Minuscules, sans accents ni ligatures, espaces réduits."""
    texte = unicodedata.normalize("NFKD", str(texte).replace("œ", "oe").replace("Œ", "oe"))
    # NFKD écrit aussi « m² » sous la forme « m2 ».
    texte = "".join(c for c in texte if not unicodedata.combining(c))
    return " ".join(texte.casefold().split())


def _variantes(mot):
    formes = {mot}
    if mot.endswith("aux"):
        formes.add(mot[:-3] + "al")
    if mot.endswith("al"):
        formes.add(mot[:-2] + "aux")
    if mot.endswith(("s", "x")):
        formes.add(mot[:-1])
    else:
        formes.update({mot + "s", mot + "x"})
    for groupe in _SYNONYMES:
        if mot in groupe:
            formes |= groupe
    return formes


def unite_correspond(saisie_unite, unite_attendue):
    """Vrai si l'unité écrite par l'élève est celle attendue (ou une forme usuelle)."""
    if not unite_attendue or not str(unite_attendue).strip():
        return False
    ecrite = _forme(saisie_unite)
    attendue = _forme(unite_attendue)
    return bool(_variantes(ecrite) & _variantes(attendue))


def lire_nombre(saisie, unite=None):
    """Retourne (statut, valeur) avec statut 'vide', 'valide' ou 'invalide'."""
    if not valeur_renseignee(saisie):
        return "vide", None
    if isinstance(saisie, bool):
        return "invalide", None
    if isinstance(saisie, (int, float)):
        return "valide", float(saisie)
    texte = str(saisie).translate(_ESPACES).strip()
    m = _NOMBRE.fullmatch(texte)
    if not m:
        return "invalide", None
    if m["unite"] and not unite_correspond(m["unite"], unite):
        return "invalide", None
    nombre = float(m["entier"].replace(" ", "") + ("." + m["decimales"] if m["decimales"] else ""))
    return "valide", (-nombre if m["signe"] in ("-", "−") else nombre)


def message_saisie_invalide(champ):
    unite = str(champ.get("unite") or "").strip()
    exemple = "12,5 ou 1 000"
    if unite:
        return f"écris uniquement un nombre (par exemple {exemple}), éventuellement suivi de « {unite} »."
    return f"écris uniquement un nombre (par exemple {exemple})."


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
    """Champs dont la saisie est illisible : ils bloquent la vérification."""
    return [champ for champ, statut in statuts_champs(champs, saisies) if statut == INVALIDE]


def bilan_champs(champs, saisies):
    """{'bonnes', 'total', 'complet', 'invalides'} ; None sans champ évaluable."""
    statuts = statuts_champs(champs, saisies)
    if not statuts:
        return None
    return {
        "bonnes": sum(1 for _, s in statuts if s is JUSTE),
        "total": len(statuts),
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
