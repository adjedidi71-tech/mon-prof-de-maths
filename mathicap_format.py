"""MathiCap - écriture française des nombres dans les textes (lot 4 bis, 2/12/2026).

Fonction commune à utiliser À LA SOURCE, au moment où un générateur insère une
valeur dans un énoncé, un libellé ou une correction. Elle ne change jamais la
valeur interne ni la réponse attendue : seul le texte affiché est concerné.

Conventions :
- espace insécable entre groupes de trois chiffres dès 1 000 (« 19 600 g ») ;
- virgule décimale (« 6,6 L ») ; `decimales=2` pour les montants (« 12,90 € ») ;
- signe moins typographique « − » (futurs chapitres) ;
- ne pas utiliser pour les années, dates, échelles d'écriture imposée,
  identifiants ou numéros de modèles : les écrire tels quels.
"""

import re

ESPACE_MILLIERS = " "


def _grouper(entier):
    chiffres = str(entier)
    groupes = []
    while len(chiffres) > 3:
        groupes.insert(0, chiffres[-3:])
        chiffres = chiffres[:-3]
    groupes.insert(0, chiffres)
    return ESPACE_MILLIERS.join(groupes)


def nombre_fr(valeur, decimales=None):
    """Écrit un nombre à la française.

    `decimales=None` : décimales utiles seulement (2,5 ; 6 ; 1 000,25).
    `decimales=2` : montant en euros avec deux décimales s'il n'est pas entier
    (12,90 ; mais 15 reste 15).
    """
    if isinstance(valeur, bool):
        raise TypeError("booléen")
    negatif = valeur < 0
    valeur = abs(valeur)
    if isinstance(valeur, float) and not valeur.is_integer():
        texte = f"{valeur:.{decimales if decimales is not None else 6}f}"
        if decimales is None:
            texte = texte.rstrip("0").rstrip(".")
        entier, _, frac = texte.partition(".")
        texte = _grouper(int(entier)) + ("," + frac if frac else "")
    else:
        texte = _grouper(int(round(valeur)))
    return ("−" if negatif else "") + texte


def montant_fr(valeur):
    """Montant en euros : « 12,90 », « 4,10 », « 15 »."""
    return nombre_fr(valeur, decimales=2)


def pourcentage(partie, total):
    """Pourcentage entier affiché à l'élève, arrondi comme au collège.

    `round()` de Python arrondit 72,5 à 72 (au nombre pair) ; ici 72,5 donne 73.
    Affichage seulement : les seuils se comparent toujours aux valeurs exactes.
    """
    return (200 * partie + total) // (2 * total) if total else 0


_ZEROS_INUTILES = re.compile(r"(?<![\d,.])(\d{1,3}(?: \d{3})*|\d+),0+(?![\d,])")


def sans_zeros_inutiles(texte):
    """« 15,00 € » → « 15 € », « 2,0 km » → « 2 km » ; « 12,90 € », « 0,60 € »
    et « 2,05 km » restent inchangés.

    Décision du 2/12/2026 : une valeur entière s'écrit sans décimales, même
    dans un calcul où apparaît un prix avec centimes. Passe d'affichage finale,
    appliquée après les relectures internes de la banque qui lisent encore
    « 3,00 kg » dans les énoncés ; les valeurs internes ne changent pas.
    """
    if not isinstance(texte, str) or ",0" not in texte:
        return texte
    return _ZEROS_INUTILES.sub(r"\1", texte)
