"""MathiCap - dictionnaire commun des unités de réponse (lot 4 bis, 2/12/2026).

Seule référence pour savoir si l'unité écrite par l'élève correspond à
l'unité attendue par un champ (`champ["unite"]`). Chaque entrée regroupe le
singulier, le pluriel et les synonymes admis d'une même unité. Pour un
nouveau chapitre, ajouter une entrée ici (et un test) suffit.

Règles :
- l'unité reste facultative : « 12 » vaut « 12 € » ;
- la comparaison ignore les majuscules, les accents et les ligatures
  (« pieces », « Boites », « noeuds ») ;
- aucune forme n'est fabriquée automatiquement (pas de troncature : ni
  « cristau », ni « cristals ») ;
- une unité attendue absente du dictionnaire n'admet que sa forme exacte.
"""
import unicodedata

# (singulier, pluriel, *synonymes). Les unités de mesure sont invariables.
_ENTREES = (
    # Monnaie, durées, longueurs, masses, contenances, aires.
    ("€", "€", "euro", "euros", "eur"),
    ("min", "min", "minute", "minutes", "mn"),
    ("h", "h", "heure", "heures"),
    ("jour", "jours"),
    ("km", "km", "kilomètre", "kilomètres"),
    ("m", "m", "mètre", "mètres"),
    ("cm", "cm", "centimètre", "centimètres"),
    ("kg", "kg", "kilogramme", "kilogrammes"),
    ("g", "g", "gramme", "grammes"),
    ("L", "L", "litre", "litres"),
    ("cL", "cL", "centilitre", "centilitres"),
    ("m²", "m²", "m2", "mètre carré", "mètres carrés"),
    # Objets et personnes comptés (singulier, pluriel).
    ("adversaire", "adversaires"), ("badge", "badges"), ("batterie", "batteries"),
    ("ballon", "ballons"), ("BD", "BD"), ("bidon", "bidons"), ("bille", "billes"), ("billet", "billets"), ("biscuit", "biscuits"),
    ("bouteille", "bouteilles"), ("boîte", "boîtes"), ("bracelet", "bracelets"), ("cadre", "cadres"),
    ("car", "cars"), ("caisse", "caisses"), ("carreau", "carreaux"), ("carte", "cartes"), ("carton", "cartons"),
    ("casier", "casiers"), ("coffre", "coffres"), ("cristal", "cristaux"),
    ("dessin", "dessins"), ("drone", "drones"), ("emplacement", "emplacements"),
    ("enveloppe", "enveloppes"), ("fanion", "fanions"), ("feuille", "feuilles"),
    ("graine", "graines"), ("hélice", "hélices"), ("joueur", "joueurs"),
    ("kit", "kits"), ("lot", "lots"), ("manga", "mangas"), ("match", "matchs"), ("melon", "melons"),
    ("mission", "missions"), ("moteur", "moteurs"), ("navette", "navettes"),
    ("nœud", "nœuds"), ("page", "pages"), ("panneau", "panneaux"), ("paquet", "paquets"),
    ("parcelle", "parcelles"), ("partie", "parties"), ("personne", "personnes"),
    ("pile", "piles"), ("pièce", "pièces"), ("place", "places"), ("planche", "planches"),
    ("plant", "plants"), ("point", "points"), ("portion", "portions"), ("pot", "pots"),
    ("robinet", "robinets"), ("robot", "robots"), ("rouleau", "rouleaux"),
    ("répétition", "répétitions"), ("sachet", "sachets"), ("sac", "sacs"),
    ("série", "séries"), ("tirage", "tirages"), ("tour", "tours"), ("trajet", "trajets"),
    ("unité", "unités"), ("volant", "volants"), ("vêtement", "vêtements"),
    ("économiseur", "économiseurs"), ("élève", "élèves"), ("énigme", "énigmes"),
    ("équipe", "équipes"), ("équipement", "équipements"),
    # Problèmes N9 variés (25/12/2026).
    ("bus", "bus"), ("carnet", "carnets"), ("colis", "colis"), ("dalle", "dalles"),
    ("fois", "fois"), ("groupe", "groupes"), ("gâteau", "gâteaux"),
    ("lanterne", "lanternes"), ("objet", "objets"), ("perle", "perles"),
    ("rangée", "rangées"), ("tramway", "tramways", "tram", "trams"),
)


def normaliser_unite(texte):
    """Minuscules, sans accents ni ligatures, espaces réduits (« m² » → « m2 »)."""
    texte = str(texte).replace("œ", "oe").replace("Œ", "oe")
    texte = unicodedata.normalize("NFKD", texte)
    texte = "".join(c for c in texte if not unicodedata.combining(c))
    return " ".join(texte.casefold().split())


FORMES = {}
for _entree in _ENTREES:
    _formes = frozenset(normaliser_unite(f) for f in _entree)
    for _forme in _formes:
        # Une forme ne peut appartenir qu'à une seule unité.
        assert FORMES.get(_forme, _formes) == _formes, _forme
        FORMES[_forme] = _formes


def unite_connue(unite):
    return normaliser_unite(unite) in FORMES


def unite_conforme(ecrite, attendue):
    """Vrai si l'unité écrite est une forme admise de l'unité attendue."""
    if not attendue or not str(attendue).strip():
        return False
    ecrite, attendue = normaliser_unite(ecrite), normaliser_unite(attendue)
    return ecrite in FORMES.get(attendue, {attendue})
