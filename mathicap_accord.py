"""MathiCap - accord au singulier après le nombre 1 (2 décembre 2026).

Un générateur écrit « {n} fanions » ; quand le tirage donne n = 1, le texte
devient « 1 fanions ». `accorder_un` rétablit le singulier du nom et des
adjectifs qui le suivent (« 1 fanion », « 1 énigme difficile »,
« 1 nouvelle photographie »). Les noms invariables (colis, fois, châssis)
ne changent pas. Seul le texte affiché est concerné : valeurs, réponses
attendues et raisonnements restent identiques.

Pour un nouveau chapitre : ajouter le couple (singulier, pluriel) ici ou dans
`mathicap_unites`, et le test correspondant.
"""
import re

from mathicap_unites import _ENTREES

# Noms comptés qui ne sont pas des unités de réponse.
_NOMS_SUPPLEMENTAIRES = (
    ("aventurier", "aventuriers"), ("photo", "photos"),
    ("photographie", "photographies"), ("bracelet", "bracelets"),
    ("cliente", "clientes"), ("client", "clients"), ("participant", "participants"),
)

# Adjectifs et participes qui suivent ou précèdent le nom.
_ADJECTIFS = {
    "difficiles": "difficile", "faciles": "facile", "moyennes": "moyenne",
    "manquants": "manquant", "manquantes": "manquante",
    "restants": "restant", "restantes": "restante",
    "disponibles": "disponible", "nécessaires": "nécessaire",
    "supplémentaires": "supplémentaire", "complets": "complet",
    "complètes": "complète", "entiers": "entier", "entières": "entière",
    "utilisés": "utilisé", "utilisées": "utilisée",
    "inutilisés": "inutilisé", "inutilisées": "inutilisée",
    "nouveaux": "nouveau", "nouvelles": "nouvelle",
    "derniers": "dernier", "dernières": "dernière",
    "achetés": "acheté", "achetées": "achetée",
}

_NOMS = {}
for _entree in (*_ENTREES, *_NOMS_SUPPLEMENTAIRES):
    _sing, _plur = _entree[0], _entree[1]
    if _sing != _plur and _plur.endswith(("s", "x")) and " " not in _plur:
        _NOMS[_plur] = _sing

_MOTS = {**_NOMS, **_ADJECTIFS}
# « 1 » isolé : ni « 11 », ni « 0,1 », ni le dernier groupe de « 2 001 ».
_UN = r"(?<![\d,.])(?<!\d[  ])\b1([  ]+)(\*\*)?"
_MOT = r"[a-zàâçéèêëîïôûùüÿœ]+"
_GROUPE = re.compile(_UN + rf"((?:{_MOT})(?:[  ]+{_MOT})?)\b")

# Accords du verbe, limités aux phrases réellement produites par la banque.
_VERBES = (
    ("1 nouvelle photographie seront ajoutées", "1 nouvelle photographie sera ajoutée"),
)


def _singulier(mots):
    """Met au singulier une suite « [adj] nom [adj] » si chaque mot est connu."""
    sortie = []
    nom_vu = False
    for i, mot in enumerate(mots):
        if mot in _NOMS and not nom_vu:
            sortie.append(_NOMS[mot]); nom_vu = True
        elif mot in _ADJECTIFS:
            sortie.append(_ADJECTIFS[mot])
        elif i == 0:
            return None
        else:
            # Mot suivant inconnu (verbe, préposition…) : on s'arrête avant lui.
            return sortie, mots[i:]
    return sortie, []


def accorder_un(texte):
    """Accorde au singulier le groupe nominal qui suit le nombre 1."""
    if not isinstance(texte, str) or "1" not in texte:
        return texte

    def remplacer(m):
        espace, gras, groupe = m.group(1), m.group(2) or "", m.group(3)
        mots = re.split(r"([  ]+)", groupe)
        termes, espaces = mots[0::2], mots[1::2]
        resultat = _singulier(termes)
        if resultat is None:
            return m.group(0)
        accordes, reste = resultat
        tous = accordes + reste
        texte_groupe = tous[0] + "".join(e + t for e, t in zip(espaces, tous[1:]))
        return f"1{espace}{gras}{texte_groupe}"

    texte = _GROUPE.sub(remplacer, texte)
    for avant, apres in _VERBES:
        texte = texte.replace(avant, apres)
    return texte


def accorder_exercice(exercice):
    """Applique `accorder_un` à l'énoncé, à la correction et aux libellés."""
    if not isinstance(exercice, dict):
        return exercice
    for cle in ("enonce", "correction"):
        if isinstance(exercice.get(cle), str):
            exercice[cle] = accorder_un(exercice[cle])
    for champ in exercice.get("champs_reponse") or ():
        if isinstance(champ.get("libelle"), str):
            champ["libelle"] = accorder_un(champ["libelle"])
    return exercice
