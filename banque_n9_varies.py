"""MathiCap - 13 problèmes N9 sans choix d'offres (plan validé par Amor le 25/12/2026).

Quatre raisonnements presque absents du N9 : temps et rythmes (F5), multiples
et diviseurs (F9), ce qui limite la fabrication (F6), quantité à retrouver (F1).

Règles communes : 5 questions, une seule réponse numérique par question, un
« Nouveau défi » avant la question 5, aucune opération dictée, aucun résultat
négatif, cinq réponses différentes. L'énoncé, les réponses attendues et la
correction viennent du même tirage. Les multiples et diviseurs communs se
trouvent par des listes courtes, sans les mots PGCD et PPCM (Amor, 7/12/2026).

Module indépendant : `banque_priorites` l'importe et ajoute les accords.
"""
import random
from math import gcd

from mathicap_format import montant_fr, nombre_fr as n

CATEGORIES = {"B": "Coûts et budgets", "C": "Comparaisons et décisions",
              "D": "Durées et distances", "L": "Lots, capacités et partages",
              "Q": "Quantités et totaux", "R": "Restes et écarts"}
CONSIGNE = ("*Écris tes calculs et ton raisonnement au brouillon. Les champs de "
            "réponse sont notés automatiquement ; compare ta méthode avec la correction.*")
ESSAIS = 20000


def _tirer(identifiant, seed, tirage):
    """Premier tirage conforme : `tirage(rng)` renvoie un exercice ou None."""
    if seed is None:
        seed = random.randrange(1, 2**31)
    rng = random.Random(f"{identifiant}|{seed}")
    for _ in range(ESSAIS):
        contenu = tirage(rng)
        if contenu is None:
            continue
        valeurs = [r[1] for r in contenu["reponses"]]
        # Cinq réponses différentes, jamais 0 ni 1 (accords et cas triviaux).
        if len(set(valeurs)) == 5 and min(valeurs) >= 2:
            return _exercice(identifiant, seed, **contenu)
    raise RuntimeError(f"{identifiant} : aucun tirage conforme")


def _exercice(identifiant, seed, titre, intro, questions, defi, reponses):
    champs, correction = [], []
    for i, (libelle, valeur, unite, code, corps) in enumerate(reponses, 1):
        champs.append({"id": f"r{i}", "question": i, "libelle": libelle,
                       "type": "nombre", "attendu": valeur, "unite": unite,
                       "mathicap_competence": CATEGORIES[code]})
        ecrit = montant_fr(valeur) if unite == "€" else n(valeur)
        correction.append(f"**Réponse {i} — {libelle} : {ecrit} {unite}**\n\n{corps}")
    lignes = [f"{i}. {q}" for i, q in enumerate(questions, 1)]
    lignes.insert(4, f"**Nouveau défi :** {defi}")
    enonce = "\n\n".join([f"**{titre}**", *intro, "**Questions**", *lignes, CONSIGNE])
    return {"id": identifiant, "titre": titre, "seed": seed, "enonce": enonce,
            "correction": "\n\n".join(correction), "reponse_attendue": None,
            "champs_reponse": champs, "mathicap_questions_uniformisees": 3,
            "mathicap_niveau_pedagogique": 9,
            "mathicap_revision_n9": "problemes-varies-20261225"}


def _division(a, b):
    q, r = divmod(a, b)
    return f"{n(a)} ÷ {n(b)} = {n(q)}" + (f", reste {n(r)}" if r else "")


def _duree(minutes):
    h, m = divmod(minutes, 60)
    return f"{h} h {m}" if m else f"{h} heure{'s' if h > 1 else ''}"


def _diviseurs_decroissants(nombre, jusqua):
    return [d for d in range(nombre, jusqua - 1, -1) if nombre % d == 0]


def _liste(nombres):
    return ", ".join(n(x) for x in nombres)


# --- F5 : temps et rythmes ---------------------------------------------------

def generer_modele_p9_m26(seed=None):
    """Bassin rempli par une pompe et vidé par une fuite."""
    def tirage(rng):
        depart = rng.randrange(200, 950, 50)
        pompe, fuite = rng.randint(12, 30), rng.randint(2, 6)
        duree = rng.randrange(60, 185, 5)
        avant, arret = rng.choice((30, 40, 45, 60)), rng.choice((10, 15, 20, 30))
        gain = pompe - fuite
        manque = gain * duree
        if manque % 50 or manque > 3000 or avant + 10 > duree or arret * fuite % gain:
            return None
        plein = depart + manque
        apres = depart + avant * gain
        bas = apres - arret * fuite
        reste = (plein - bas) // gain
        total = avant + arret + reste
        return dict(
            titre="Le bassin qui fuit",
            intro=[f"Un bassin de {n(plein)} L contient déjà {n(depart)} L d'eau. Une pompe y "
                   f"verse {pompe} L par minute, mais une fuite lui fait perdre {fuite} L par minute."],
            questions=["Combien de litres manque-t-il pour que le bassin soit plein ?",
                       "De combien de litres l'eau augmente-t-elle réellement chaque minute ?",
                       "En combien de minutes le bassin sera-t-il plein ?",
                       "Combien de litres la fuite aura-t-elle fait perdre pendant ce temps ?",
                       "Combien de minutes faudra-t-il au total pour remplir le bassin ?"],
            defi=f"on recommence avec {n(depart)} L dans le bassin. Au bout de {avant} minutes, la "
                 f"pompe s'arrête pendant {arret} minutes, mais la fuite continue. La pompe "
                 "repart ensuite normalement.",
            reponses=[
                ("Eau manquante", manque, "L", "R",
                 f"{n(plein)} − {n(depart)} = {n(manque)} L."),
                ("Augmentation par minute", gain, "L", "Q",
                 f"La pompe ajoute {pompe} L et la fuite enlève {fuite} L : {pompe} − {fuite} = {gain} L par minute."),
                ("Durée de remplissage", duree, "min", "D",
                 f"Il manque {n(manque)} L (réponse 1) et l'eau augmente de {gain} L par minute (réponse 2).\n\n"
                 f"{n(manque)} ÷ {gain} = {duree} minutes."),
                ("Eau perdue par la fuite", fuite * duree, "L", "Q",
                 f"La fuite dure {duree} minutes (réponse 3) : {duree} × {fuite} = {n(fuite * duree)} L."),
                ("Durée totale avec l'arrêt", total, "min", "D",
                 f"Après {avant} minutes : {n(depart)} + {avant} × {gain} = {n(apres)} L.\n\n"
                 f"Pendant l'arrêt, seule la fuite agit : {n(apres)} − {arret} × {fuite} = {n(bas)} L.\n\n"
                 f"Il manque encore {n(plein)} − {n(bas)} = {n(plein - bas)} L, soit "
                 f"{n(plein - bas)} ÷ {gain} = {reste} minutes.\n\n"
                 f"**Durée totale : {avant} + {arret} + {reste} = {total} minutes.**")])
    return _tirer("P9-M26", seed, tirage)


def generer_modele_p9_m27(seed=None):
    """Deux cyclistes l'un vers l'autre, puis un départ décalé."""
    def tirage(rng):
        lina, sami = rng.randrange(160, 310, 10), rng.randrange(160, 310, 10)
        ensemble = lina + sami
        duree, retard = rng.randint(20, 40), rng.randint(4, 15)
        apres = rng.randint(8, 15)
        if lina == sami or lina * retard % ensemble:
            return None
        distance = ensemble * duree
        seule = lina * retard
        restante = distance - seule
        suite = restante // ensemble
        if suite == retard:  # « 14 + 14 » : on ne verrait pas d'où vient chaque nombre
            return None
        return dict(
            titre="La rencontre à vélo",
            intro=[f"Lina et Sami habitent à {n(distance)} m l'un de l'autre. Ils partent en même "
                   "temps, l'un vers l'autre, sur la même piste cyclable.",
                   f"Lina parcourt {lina} m par minute et Sami {sami} m par minute."],
            questions=["De combien de mètres se rapprochent-ils chaque minute ?",
                       f"Quelle distance les sépare encore après {apres} minutes ?",
                       "Après combien de minutes se rencontrent-ils ?",
                       "À quelle distance de chez Lina se rencontrent-ils ?",
                       "Combien de minutes après le départ de Lina se rencontrent-ils ?"],
            defi=f"un autre jour, ils font le même trajet à la même allure, mais Sami part "
                 f"{retard} minutes après Lina.",
            reponses=[
                ("Rapprochement par minute", ensemble, "m", "D",
                 f"Ils avancent l'un vers l'autre : {lina} + {sami} = {ensemble} m par minute."),
                ("Distance restante", distance - ensemble * apres, "m", "D",
                 f"En {apres} minutes, ils se rapprochent de {apres} × {ensemble} = {n(apres * ensemble)} m.\n\n"
                 f"{n(distance)} − {n(apres * ensemble)} = {n(distance - ensemble * apres)} m."),
                ("Durée avant la rencontre", duree, "min", "D",
                 f"Ils se rapprochent de {ensemble} m par minute (réponse 1) : "
                 f"{n(distance)} ÷ {ensemble} = {duree} minutes."),
                ("Distance parcourue par Lina", lina * duree, "m", "D",
                 f"Lina roule pendant {duree} minutes (réponse 3) : {duree} × {lina} = {n(lina * duree)} m."),
                ("Durée depuis le départ de Lina", retard + suite, "min", "D",
                 f"Lina roule d'abord seule : {retard} × {lina} = {n(seule)} m.\n\n"
                 f"Quand Sami part, il reste {n(distance)} − {n(seule)} = {n(restante)} m entre eux.\n\n"
                 f"Ils roulent ensuite tous les deux : {n(restante)} ÷ {ensemble} = {suite} minutes.\n\n"
                 f"**Depuis le départ de Lina : {retard} + {suite} = {retard + suite} minutes.**")])
    return _tirer("P9-M27", seed, tirage)


def generer_modele_p9_m28(seed=None):
    """Groupes entrant à intervalle régulier : intervalles et présence simultanée."""
    def tirage(rng):
        groupes, eleves = rng.randint(9, 15), rng.randint(10, 18)
        ecart, visite = rng.randint(5, 9), rng.randrange(30, 65, 5)
        groupes2, limite = groupes + rng.randint(2, 6), rng.choice((120, 150, 180))
        autres = visite // ecart
        if visite % ecart == 0 or autres + 1 >= groupes or limite <= visite:
            return None
        ecart2, reste = divmod(limite - visite, groupes2 - 1)
        if not 3 <= ecart2 <= 12 or ecart2 == ecart:
            return None
        entrees = (groupes - 1) * ecart
        fin = (f"\n\nAvec {ecart2 + 1} minutes d'écart, il faudrait {groupes2 - 1} × {ecart2 + 1} = "
               f"{(groupes2 - 1) * (ecart2 + 1)} minutes : c'est trop." if reste else "")
        return dict(
            titre="Les visites du musée",
            intro=[f"{groupes} groupes de {eleves} élèves visitent un musée. Un groupe entre toutes "
                   f"les {ecart} minutes et chaque visite dure {visite} minutes."],
            questions=["Combien de minutes séparent l'entrée du premier groupe et celle du dernier ?",
                       "Combien de minutes séparent l'entrée du premier groupe et la sortie du dernier ?",
                       "Combien de groupes, au maximum, sont dans le musée en même temps ?",
                       "Combien d'élèves, au maximum, sont dans le musée en même temps ?",
                       "Quel est le plus grand écart possible, en minutes, entre deux entrées ?"],
            defi=f"{groupes2} groupes viennent le lendemain, pour des visites de même durée. Le dernier "
                 f"groupe doit être sorti au plus tard {_duree(limite)} après l'entrée du premier. "
                 "L'écart entre deux entrées est un nombre entier de minutes, toujours le même.",
            reponses=[
                ("Durée entre la première et la dernière entrée", entrees, "min", "D",
                 f"Entre {groupes} entrées, il y a {groupes - 1} intervalles : "
                 f"{groupes - 1} × {ecart} = {entrees} minutes."),
                ("Durée jusqu'à la dernière sortie", entrees + visite, "min", "D",
                 f"Le dernier groupe entre après {entrees} minutes (réponse 1) et reste {visite} minutes : "
                 f"{entrees} + {visite} = {entrees + visite} minutes."),
                ("Groupes présents en même temps", autres + 1, "groupes", "L",
                 f"{_division(visite, ecart)}.\n\nPendant la visite d'un groupe, {autres} autres groupes "
                 f"ont le temps d'entrer. Avec lui, cela fait {autres} + 1 = {autres + 1} groupes."),
                ("Élèves présents en même temps", (autres + 1) * eleves, "élèves", "Q",
                 f"{autres + 1} groupes (réponse 3) : {autres + 1} × {eleves} = {(autres + 1) * eleves} élèves."),
                ("Plus grand écart entre deux entrées", ecart2, "min", "D",
                 f"{_duree(limite)} = {limite} minutes. Le dernier groupe doit entrer au plus tard après "
                 f"{limite} − {visite} = {limite - visite} minutes.\n\n"
                 f"Entre {groupes2} entrées, il y a {groupes2 - 1} intervalles : "
                 f"{_division(limite - visite, groupes2 - 1)}.{fin}\n\n"
                 f"**Plus grand écart possible : {ecart2} minutes.**")])
    return _tirer("P9-M28", seed, tirage)


def generer_modele_p9_m29(seed=None):
    """Deux imprimantes ensemble, puis une panne."""
    def tirage(rng):
        journaux, pages = rng.randrange(90, 310, 10), rng.choice((4, 8, 12, 16))
        ancienne, nouvelle = rng.randrange(10, 26, 2), rng.randrange(20, 46, 2)
        panne = rng.randint(6, 20)
        total, ensemble = journaux * pages, ancienne + nouvelle
        if (nouvelle < ancienne + 6 or not 600 <= total <= 2400 or total % ancienne
                or total % ensemble or total <= ensemble * (panne + 3)
                or (total - ensemble * panne) % ancienne):
            return None
        duree = total // ensemble
        reste = total - ensemble * panne
        fin = reste // ancienne
        return dict(
            titre="L'impression du journal",
            intro=[f"Le collège imprime {journaux} journaux de {pages} pages. L'ancienne imprimante "
                   f"sort {ancienne} pages par minute et la nouvelle {nouvelle} pages par minute."],
            questions=["Combien de pages faut-il imprimer ?",
                       "Combien de minutes faudrait-il à l'ancienne imprimante seule ?",
                       "Combien de minutes faut-il si les deux imprimantes fonctionnent en même temps ?",
                       "Dans ce cas, combien de pages de plus que l'ancienne la nouvelle imprime-t-elle ?",
                       "Combien de minutes l'impression dure-t-elle au total ?"],
            defi=f"les deux imprimantes démarrent ensemble, mais la nouvelle tombe en panne après "
                 f"{panne} minutes. L'ancienne termine seule.",
            reponses=[
                ("Pages à imprimer", total, "pages", "Q", f"{journaux} × {pages} = {n(total)} pages."),
                ("Durée avec l'ancienne seule", total // ancienne, "min", "D",
                 f"{n(total)} pages (réponse 1) : {n(total)} ÷ {ancienne} = {total // ancienne} minutes."),
                ("Durée avec les deux", duree, "min", "D",
                 f"Ensemble, elles sortent {ancienne} + {nouvelle} = {ensemble} pages par minute.\n\n"
                 f"{n(total)} ÷ {ensemble} = {duree} minutes."),
                ("Pages de plus avec la nouvelle", (nouvelle - ancienne) * duree, "pages", "R",
                 f"Les deux imprimantes fonctionnent pendant {duree} minutes (réponse 3).\n\n"
                 f"Nouvelle imprimante : {nouvelle} × {duree} = {n(nouvelle * duree)} pages.\n\n"
                 f"Ancienne imprimante : {ancienne} × {duree} = {n(ancienne * duree)} pages.\n\n"
                 f"Différence : {n(nouvelle * duree)} − {n(ancienne * duree)} = {n((nouvelle - ancienne) * duree)} pages.\n\n"
                 f"*Autre méthode, plus rapide : {nouvelle} − {ancienne} = {nouvelle - ancienne} pages de plus par minute, "
                 f"donc {duree} × {nouvelle - ancienne} = {n((nouvelle - ancienne) * duree)} pages de plus.*"),
                ("Durée totale avec la panne", panne + fin, "min", "D",
                 f"Avant la panne : {panne} × {ensemble} = {n(ensemble * panne)} pages.\n\n"
                 f"Il reste {n(total)} − {n(ensemble * panne)} = {n(reste)} pages pour l'ancienne : "
                 f"{n(reste)} ÷ {ancienne} = {fin} minutes.\n\n"
                 f"**Durée totale : {panne} + {fin} = {panne + fin} minutes.**")])
    return _tirer("P9-M29", seed, tirage)


# --- F9 : multiples et diviseurs ----------------------------------------------

def generer_modele_p9_m30(seed=None):
    """Départs simultanés : multiples communs, puis comptage avec le départ initial."""
    def tirage(rng):
        bus, tram = rng.choice(((8, 12), (9, 12), (10, 15), (12, 18), (12, 20), (15, 20), (10, 25), (6, 10)))
        if rng.random() < .5:
            bus, tram = tram, bus
        navette = rng.choice((8, 9, 10, 12, 14, 15, 16, 18, 20, 24, 25))
        debut, heures = rng.randint(6, 9), rng.randint(4, 8)
        deux = bus * tram // gcd(bus, tram)
        trois = deux * navette // gcd(deux, navette)
        fin = heures * 60
        rang = trois // deux
        # Listes courtes : au plus 5 multiples à écrire.
        if (navette in (bus, tram) or not 2 <= rang <= 5 or fin // trois < 2
                or max(deux // bus, deux // tram) > 5):
            return None
        def compte(pas):
            return fin // pas + 1
        def calcul(pas):
            return (f"{_division(fin, pas)}. Avec le départ de {debut} h : "
                    f"{fin // pas} + 1 = {compte(pas)}")
        return dict(
            titre="Les départs de la gare",
            intro=[f"À {debut} h, un bus et un tramway partent ensemble de la gare. Il part ensuite un "
                   f"bus toutes les {bus} minutes et un tramway toutes les {tram} minutes.",
                   f"On observe les départs de {debut} h à {debut + heures} h. Les départs de {debut} h "
                   f"et de {debut + heures} h comptent, s'il y en a."],
            questions=[f"Combien de minutes après {debut} h partent-ils de nouveau ensemble pour la première fois ?",
                       "Combien de bus partent pendant l'observation ?",
                       "Combien de tramways partent pendant l'observation ?",
                       "Combien de fois un bus et un tramway partent-ils ensemble pendant l'observation ?",
                       "Combien de fois les trois partent-ils ensemble pendant l'observation ?"],
            defi=f"une navette part aussi à {debut} h, puis toutes les {navette} minutes.",
            reponses=[
                ("Minutes avant un nouveau départ commun", deux, "min", "D",
                 f"Bus : {_liste(range(bus, deux + 1, bus))}…\n\nTramway : {_liste(range(tram, deux + 1, tram))}…\n\n"
                 f"Le premier multiple commun à {bus} et {tram} est {deux}."),
                ("Départs de bus", compte(bus), "bus", "Q",
                 f"L'observation dure {heures} × 60 = {fin} minutes.\n\n{calcul(bus)} bus."),
                ("Départs de tramways", compte(tram), "tramways", "Q", f"{calcul(tram)} tramways."),
                ("Départs communs du bus et du tramway", compte(deux), "fois", "Q",
                 f"Ils partent ensemble toutes les {deux} minutes (réponse 1).\n\n{calcul(deux)} fois."),
                ("Départs communs des trois", compte(trois), "fois", "Q",
                 f"Le bus et le tramway partent ensemble à {_liste(range(deux, trois + 1, deux))}… minutes.\n\n"
                 f"Dans cette liste, le premier multiple de {navette} est {trois} : "
                 f"{trois} = {navette} × {trois // navette}.\n\n"
                 f"Les trois partent ensemble toutes les {trois} minutes.\n\n**{calcul(trois)} fois.**")])
    return _tirer("P9-M30", seed, tirage)


def generer_modele_p9_m31(seed=None):
    """Rangées : multiple commun, reste imposé, puis plus grand diviseur admissible."""
    def tirage(rng):
        a, b = rng.choice(((4, 6), (6, 8), (6, 9), (8, 12), (6, 10), (8, 10), (9, 12), (10, 15)))
        commun = a * b // gcd(a, b)
        reste, k = rng.randint(2, a - 1), rng.randint(4, 12)
        total = commun * k + reste
        bas = (total - rng.randint(1, commun - 1)) // 10 * 10
        haut = bas + commun // 10 * 10
        ajout, maximum = rng.randint(3, 20), rng.randint(10, 20)
        nouveau = total + ajout
        possibles = [t for t in range(bas, haut + 1) if t % a == reste and t % b == reste]
        if not 100 <= total <= 260 or haut <= bas or possibles != [total]:
            return None
        rangee = max(d for d in range(1, maximum + 1) if nouveau % d == 0)
        if rangee < 6 or not 1 <= maximum - rangee <= 4:
            return None
        essais = "\n".join(f"- Par {d} : {_division(nouveau, d)}, impossible."
                           for d in range(maximum, rangee, -1))
        return dict(
            titre="Le défilé des écoles",
            intro=["Pour un défilé, on range les élèves en rangées égales. On essaie des rangées de "
                   f"{a} élèves et des rangées de {b} élèves."],
            questions=[f"Quel est le plus petit nombre d'élèves que l'on peut ranger par {a} et aussi par {b}, sans reste ?",
                       f"Quel est le plus petit nombre d'élèves, supérieur à {b}, pour lequel il reste {reste} élèves "
                       f"par rangées de {a} et aussi par rangées de {b} ?",
                       f"Le jour du défilé, les élèves sont entre {bas} et {haut}, et il reste {reste} élèves dans les deux cas. "
                       "Combien sont-ils ?",
                       f"Combien de rangées complètes de {a} peuvent-ils former ?",
                       "Quel est le plus petit nombre de rangées possible ?"],
            defi=f"{ajout} élèves les rejoignent. Toutes les rangées doivent maintenant être complètes et "
                 f"égales, avec {maximum} élèves au plus par rangée.",
            reponses=[
                ("Plus petit nombre sans reste", commun, "élèves", "L",
                 f"Multiples de {a} : {_liste(range(a, commun + 1, a))}…\n\n"
                 f"Multiples de {b} : {_liste(range(b, commun + 1, b))}…\n\nLe premier multiple commun est {commun}."),
                ("Plus petit nombre avec ce reste", commun + reste, "élèves", "L",
                 f"On ajoute le reste au premier multiple commun (réponse 1) : {commun} + {reste} = {commun + reste} élèves."),
                ("Élèves du défilé", total, "élèves", "L",
                 f"On cherche un multiple de {commun}, plus {reste}, entre {bas} et {haut}.\n\n"
                 f"- {commun} × {k - 1} + {reste} = {n(commun * (k - 1) + reste)} : trop petit.\n"
                 f"- {commun} × {k} + {reste} = {n(total)} : convient.\n"
                 f"- {commun} × {k + 1} + {reste} = {n(commun * (k + 1) + reste)} : trop grand."),
                ("Rangées complètes", total // a, "rangées", "L",
                 f"{total} élèves (réponse 3) : {_division(total, a)}. Ils forment {total // a} rangées complètes."),
                ("Plus petit nombre de rangées", nouveau // rangee, "rangées", "L",
                 f"Il y a maintenant {total} + {ajout} = {nouveau} élèves.\n\n"
                 f"Pour avoir le moins de rangées, il faut les plus longues possible. On part de {maximum} :\n\n"
                 f"{essais}\n- Par {rangee} : {nouveau} ÷ {rangee} = {nouveau // rangee}, sans reste.\n\n"
                 f"**Il faut {nouveau // rangee} rangées de {rangee} élèves.**")])
    return _tirer("P9-M31", seed, tirage)


def generer_modele_p9_m32(seed=None):
    """Sachets identiques : diviseurs communs à deux, puis à trois quantités."""
    def tirage(rng):
        sachets = rng.randint(12, 48)
        u, v = rng.randint(2, 5), rng.randint(2, 5)
        stylos, carnets, badges = sachets * u, sachets * v, rng.randrange(20, 122, 2)
        if gcd(u, v) != 1 or max(stylos, carnets) > 200:
            return None
        trois = gcd(sachets, badges)
        essais = [d for d in range(2, sachets) if sachets % d == 0 and d != trois]
        if not essais or trois < 6 or trois == sachets:
            return None
        k = rng.choice(essais)
        petit, grand = min(stylos, carnets), max(stylos, carnets)
        liste2 = _diviseurs_decroissants(petit, sachets)
        mini = min(stylos, carnets, badges)
        liste3 = _diviseurs_decroissants(mini, trois)
        objets3 = (stylos + carnets + badges) // trois
        if len(liste2) > 7 or len(liste3) > 7 or objets3 > 45:
            return None
        autres = [x for x in (stylos, carnets, badges) if x != mini]
        if len(autres) != 2:
            return None
        return dict(
            titre="Les sachets du salon du livre",
            intro=[f"Pour le salon du livre, on répartit {stylos} stylos et {carnets} carnets dans des "
                   "sachets tous identiques, sans rien laisser."],
            questions=[f"Avec {k} sachets, combien d'objets contient chaque sachet ?",
                       "Quel est le plus grand nombre de sachets possible ?",
                       "Combien de carnets contient alors chaque sachet ?",
                       "Combien d'objets contient-il alors en tout ?",
                       "Combien d'objets contiendra chaque sachet ?"],
            defi=f"on reçoit aussi {badges} badges, à répartir de la même façon. On refait tous les "
                 "sachets, pour en avoir le plus possible.",
            reponses=[
                ("Objets par sachet au premier essai", (stylos + carnets) // k, "objets", "L",
                 f"{stylos} ÷ {k} = {stylos // k} stylos et {carnets} ÷ {k} = {carnets // k} carnets.\n\n"
                 f"{stylos // k} + {carnets // k} = {(stylos + carnets) // k} objets."),
                ("Plus grand nombre de sachets", sachets, "sachets", "L",
                 f"Le nombre de sachets doit diviser {stylos} et {carnets}.\n\n"
                 f"Diviseurs de {petit}, du plus grand au plus petit : {_liste(liste2)}…\n\n"
                 f"Le premier qui divise aussi {grand} est {sachets} : {grand} = {sachets} × {grand // sachets}."),
                ("Carnets par sachet", v, "carnets", "L",
                 f"{carnets} carnets pour {sachets} sachets (réponse 2) : {carnets} ÷ {sachets} = {v} carnets."),
                ("Objets par sachet au maximum de sachets", u + v, "objets", "Q",
                 f"Stylos : {stylos} ÷ {sachets} = {u}. Avec les {v} carnets (réponse 3) : {u} + {v} = {u + v} objets."),
                ("Objets par sachet avec les badges", objets3, "objets", "L",
                 f"Le nombre de sachets doit diviser {stylos}, {carnets} et {badges}.\n\n"
                 f"Diviseurs de {mini}, du plus grand au plus petit : {_liste(liste3)}…\n\n"
                 f"Le premier qui divise aussi {autres[0]} et {autres[1]} est {trois} : on fait {trois} sachets.\n\n"
                 f"{stylos} ÷ {trois} = {stylos // trois} stylos, {carnets} ÷ {trois} = {carnets // trois} carnets, "
                 f"{badges} ÷ {trois} = {badges // trois} badges.\n\n"
                 f"**{stylos // trois} + {carnets // trois} + {badges // trois} = {objets3} objets par sachet.**")])
    return _tirer("P9-M32", seed, tirage)


def generer_modele_p9_m33(seed=None):
    """Dalles carrées sans découpe : plus grand diviseur commun de deux longueurs."""
    def tirage(rng):
        cote = rng.choice((30, 40, 50, 60, 70, 80, 90))
        a, b = rng.randint(4, 12), rng.randint(3, 9)
        longueur, largeur = cote * a, cote * b
        petit = rng.choice((10, 15, 20, 25, 30))
        ajout, prix = rng.randrange(20, 130, 10), rng.randrange(320, 890, 10)
        if a <= b or gcd(a, b) != 1 or not 240 <= largeur <= 480 or longueur > 720:
            return None
        if petit >= cote or cote % petit:
            return None
        longueur2 = longueur + ajout
        cote2 = gcd(longueur2, largeur)
        dalles, dalles2 = a * b, longueur2 // cote2 * (largeur // cote2)
        liste1 = _diviseurs_decroissants(largeur, cote)
        liste2 = _diviseurs_decroissants(largeur, cote2)
        if cote2 < 20 or cote2 in (cote, petit) or dalles2 > 400 or max(len(liste1), len(liste2)) > 9:
            return None
        cout = dalles * prix / 100
        cout = int(cout) if cout == int(cout) else round(cout, 2)
        return dict(
            titre="Le sol de la salle de lecture",
            intro=[f"Une salle rectangulaire mesure {longueur} cm sur {largeur} cm. On couvre son sol de "
                   "dalles carrées toutes identiques, sans en couper. Le côté d'une dalle est un "
                   "nombre entier de centimètres."],
            questions=[f"Combien de dalles de {petit} cm de côté faudrait-il ?",
                       "Quel est le plus grand côté possible pour une dalle ?",
                       "Combien de ces grandes dalles faut-il ?",
                       f"Une grande dalle coûte {montant_fr(prix / 100)} €. Combien coûte le sol ?",
                       "Combien de dalles faut-il maintenant ?"],
            defi=f"avant l'achat, la longueur de la salle passe à {longueur2} cm. La largeur ne change pas. "
                 "On choisit encore les plus grandes dalles possibles.",
            reponses=[
                ("Petites dalles nécessaires", longueur // petit * (largeur // petit), "dalles", "L",
                 f"{longueur} ÷ {petit} = {longueur // petit} et {largeur} ÷ {petit} = {largeur // petit}.\n\n"
                 f"{longueur // petit} × {largeur // petit} = {n(longueur // petit * (largeur // petit))} dalles."),
                ("Plus grand côté possible", cote, "cm", "L",
                 f"Le côté doit diviser {longueur} et {largeur}.\n\n"
                 f"Diviseurs de {largeur}, du plus grand au plus petit : {_liste(liste1)}…\n\n"
                 f"Le premier qui divise aussi {longueur} est {cote} : {longueur} = {cote} × {a}."),
                ("Nombre de grandes dalles", dalles, "dalles", "L",
                 f"Avec des dalles de {cote} cm (réponse 2) : {longueur} ÷ {cote} = {a} et {largeur} ÷ {cote} = {b}.\n\n"
                 f"{a} × {b} = {dalles} dalles."),
                ("Coût du sol", cout, "€", "B",
                 f"{dalles} dalles (réponse 3) : {dalles} × {montant_fr(prix / 100)} = {montant_fr(cout)} €."),
                ("Dalles pour la nouvelle salle", dalles2, "dalles", "L",
                 f"Le côté doit maintenant diviser {longueur2} et {largeur}.\n\n"
                 f"Diviseurs de {largeur}, du plus grand au plus petit : {_liste(liste2)}…\n\n"
                 f"Le premier qui divise aussi {longueur2} est {cote2} : les dalles mesurent {cote2} cm.\n\n"
                 f"{longueur2} ÷ {cote2} = {longueur2 // cote2} et {largeur} ÷ {cote2} = {largeur // cote2}.\n\n"
                 f"**{longueur2 // cote2} × {largeur // cote2} = {dalles2} dalles.**")])
    return _tirer("P9-M33", seed, tirage)


# --- F6 : ce qui limite la fabrication ------------------------------------------

def generer_modele_p9_m34(seed=None):
    """Trois ingrédients, puis un nombre de parts qui impose les gâteaux."""
    def tirage(rng):
        oeufs, farine, sucre = rng.randint(2, 4), rng.choice((150, 200, 250, 300)), rng.choice((80, 100, 120, 150))
        s_oeufs = rng.randint(18, 48)
        s_farine, s_sucre = rng.randrange(1300, 3900, 100), rng.randrange(700, 2400, 100)
        par_gateau = rng.choice((8, 10, 12))
        maxi = s_oeufs // oeufs, s_farine // farine, s_sucre // sucre
        fait = min(maxi)
        reste = s_sucre - fait * sucre
        parts = rng.randrange(90, 230, 5)
        besoin = -(-parts // par_gateau)
        manque = besoin * farine - s_farine
        if (len(set(maxi)) < 3 or fait < 5 or max(maxi) > 18 or reste < 20 or s_farine % 1000 == 0
                or parts % par_gateau == 0 or manque < 100 or besoin > 24 or besoin <= max(maxi)):
            return None
        q = parts // par_gateau
        return dict(
            titre="Les gâteaux de la kermesse",
            intro=[f"Pour un gâteau, il faut {oeufs} œufs, {farine} g de farine et {sucre} g de sucre.",
                   f"On dispose de {s_oeufs} œufs, de {n(s_farine / 1000)} kg de farine et de "
                   f"{n(s_sucre / 1000)} kg de sucre."],
            questions=["Combien de gâteaux entiers peut-on faire avec les œufs ?",
                       "Combien de gâteaux entiers peut-on faire avec la farine ?",
                       "Combien de gâteaux entiers peut-on faire avec le sucre ?",
                       "On fait le plus de gâteaux possible. Combien de grammes de sucre reste-t-il ?",
                       "Combien de grammes de farine manque-t-il ?"],
            defi=f"on repart du stock de départ. On veut au moins {parts} parts, et un gâteau donne "
                 f"{par_gateau} parts. On ne fait que des gâteaux entiers.",
            reponses=[
                ("Gâteaux avec les œufs", maxi[0], "gâteaux", "L", f"{_division(s_oeufs, oeufs)}. On peut faire {maxi[0]} gâteaux."),
                ("Gâteaux avec la farine", maxi[1], "gâteaux", "L",
                 f"{n(s_farine / 1000)} kg = {n(s_farine)} g.\n\n{_division(s_farine, farine)}. On peut faire {maxi[1]} gâteaux."),
                ("Gâteaux avec le sucre", maxi[2], "gâteaux", "L",
                 f"{n(s_sucre / 1000)} kg = {n(s_sucre)} g.\n\n{_division(s_sucre, sucre)}. On peut faire {maxi[2]} gâteaux."),
                ("Sucre restant", reste, "g", "R",
                 f"Il faut les trois ingrédients : on fait {fait} gâteaux, le plus petit des trois nombres.\n\n"
                 f"{n(s_sucre)} − {fait} × {sucre} = {n(reste)} g."),
                ("Farine manquante", manque, "g", "R",
                 f"{_division(parts, par_gateau)} : il faut {q} + 1 = {besoin} gâteaux.\n\n"
                 f"Farine nécessaire : {besoin} × {farine} = {n(besoin * farine)} g.\n\n"
                 f"**Il manque {n(besoin * farine)} − {n(s_farine)} = {n(manque)} g de farine.**")])
    return _tirer("P9-M34", seed, tirage)


def generer_modele_p9_m35(seed=None):
    """Deux objets partagent les mêmes ressources ; celle qui limite change."""
    def tirage(rng):
        c_perles, c_fil = rng.randrange(40, 65, 5), rng.randrange(50, 75, 5)
        b_perles, b_fil = rng.randint(18, 30), rng.randrange(20, 50, 5)
        colliers = rng.randint(6, 10)
        moins = colliers - rng.randint(2, 4)
        perles, fil = rng.randrange(700, 1300, 10), rng.randrange(900, 2000, 10)

        def reste(nb):
            p, f = perles - nb * c_perles, fil - nb * c_fil
            return p, f, p // b_perles, f // b_fil
        p1, f1, bp1, bf1 = reste(colliers)
        p2, f2, bp2, bf2 = reste(moins)
        # La ressource qui limite change entre les deux commandes.
        if min(p1, f1) <= 0 or bp1 == bf1 or bp2 == bf2 or (bp1 < bf1) == (bp2 < bf2):
            return None
        fait1, fait2 = min(bp1, bf1), min(bp2, bf2)
        restantes = p1 - fait1 * b_perles
        if not 10 <= fait1 <= 35 or fait2 > 45 or restantes < 2 or fil % 100 == 0:
            return None

        def detail(p, f, bp, bf):
            limite = "Les perles limitent" if bp < bf else "Le fil limite"
            return (f"- Perles : {_division(p, b_perles)}, donc {bp} bracelets.\n"
                    f"- Fil : {_division(f, b_fil)}, donc {bf} bracelets.\n\n"
                    f"**{limite} : on peut faire {min(bp, bf)} bracelets.**")
        return dict(
            titre="L'atelier de bijoux",
            intro=[f"Un collier demande {c_perles} perles et {c_fil} cm de fil. Un bracelet demande "
                   f"{b_perles} perles et {b_fil} cm de fil.",
                   f"L'atelier a {n(perles)} perles et {montant_fr(fil / 100)} m de fil. Il doit d'abord faire "
                   f"{colliers} colliers, puis le plus de bracelets possible."],
            questions=[f"Combien de perles utilisent les {colliers} colliers ?",
                       "Combien de centimètres de fil reste-t-il après les colliers ?",
                       "Combien de bracelets peut-on faire ensuite ?",
                       "Combien de perles reste-t-il à la fin ?",
                       "Combien de bracelets peut-on faire maintenant ?"],
            defi=f"avant de commencer, la commande passe de {colliers} à {moins} colliers. "
                 "Le stock de perles et de fil est celui du départ.",
            reponses=[
                ("Perles pour les colliers", colliers * c_perles, "perles", "Q",
                 f"{colliers} × {c_perles} = {n(colliers * c_perles)} perles."),
                ("Fil restant après les colliers", f1, "cm", "R",
                 f"{montant_fr(fil / 100)} m = {n(fil)} cm.\n\n{n(fil)} − {colliers} × {c_fil} = {n(f1)} cm."),
                ("Bracelets réalisables", fait1, "bracelets", "L",
                 f"Il reste {n(perles)} − {n(colliers * c_perles)} = {n(p1)} perles et {n(f1)} cm de fil (réponse 2).\n\n"
                 + detail(p1, f1, bp1, bf1)),
                ("Perles restantes", restantes, "perles", "R",
                 f"{n(p1)} − {fait1} × {b_perles} = {n(restantes)} perles."),
                ("Bracelets après le changement", fait2, "bracelets", "L",
                 f"Pour {moins} colliers, il reste :\n\n"
                 f"- {n(perles)} − {moins} × {c_perles} = {n(p2)} perles ;\n"
                 f"- {n(fil)} − {moins} × {c_fil} = {n(f2)} cm de fil.\n\nNombre de bracelets possible :\n\n" + detail(p2, f2, bp2, bf2))])
    return _tirer("P9-M35", seed, tirage)


def generer_modele_p9_m36(seed=None):
    """Matériel et temps de travail : ce qui limite, puis élèves à ajouter."""
    def tirage(rng):
        feuilles, minutes = rng.choice((2, 3)), rng.choice((10, 15, 20))
        eleves, temps = rng.randint(3, 7), rng.choice((60, 90, 120))
        pochettes, par_pochette, dechirees = rng.randint(3, 5), rng.choice((20, 24, 25, 30)), rng.randint(3, 9)
        boites, par_boite = rng.randint(3, 6), rng.choice((6, 8, 9, 10, 12))
        if temps % minutes:
            return None
        chacun = temps // minutes
        utilisables = pochettes * par_pochette - dechirees
        bougies = boites * par_boite
        maxi = utilisables // feuilles, bougies, eleves * chacun
        fait = min(maxi)
        reste = utilisables - fait * feuilles
        cible = rng.randrange(fait + 5, fait + 45)
        besoin = -(-cible // chacun)
        if len(set(maxi)) < 3 or not 12 <= fait <= 45 or reste < 2 or not 2 <= besoin - eleves <= 6:
            return None
        q, r = divmod(cible, chacun)
        arrondi = f" Il faut {q} + 1 = {besoin} élèves." if r else ""
        limite = ("les feuilles", "les bougies", "le temps")[maxi.index(fait)]
        return dict(
            titre="Les lanternes de la fête",
            intro=[f"Une lanterne demande {feuilles} feuilles, une bougie et {minutes} minutes de travail "
                   "d'un élève. Chaque élève fabrique ses lanternes seul.",
                   f"{eleves} élèves travaillent chacun pendant {_duree(temps)}. Ils ont {pochettes} pochettes de "
                   f"{par_pochette} feuilles, mais {dechirees} feuilles sont déchirées. Ils ont aussi "
                   f"{boites} boîtes de {par_boite} bougies."],
            questions=["Combien de feuilles sont utilisables ?",
                       "De combien de minutes de travail l'équipe dispose-t-elle en tout ?",
                       "Combien de lanternes l'équipe peut-elle fabriquer au maximum ?",
                       "Combien de feuilles utilisables reste-t-il alors ?",
                       "Combien d'élèves supplémentaires faut-il au minimum ?"],
            defi=f"on veut {cible} lanternes dans le même temps de {_duree(temps)}. Tout le matériel "
                 "manquant est fourni.",
            reponses=[
                ("Feuilles utilisables", utilisables, "feuilles", "Q",
                 f"{pochettes} × {par_pochette} − {dechirees} = {utilisables} feuilles."),
                ("Temps de travail total", eleves * temps, "min", "D",
                 f"{_duree(temps)} = {temps} minutes. {eleves} × {temps} = {n(eleves * temps)} minutes."),
                ("Lanternes réalisables", fait, "lanternes", "L",
                 f"- Feuilles : {_division(utilisables, feuilles)}, donc {maxi[0]} lanternes.\n"
                 f"- Bougies : {boites} × {par_boite} = {bougies}, donc {bougies} lanternes.\n"
                 f"- Temps : {n(eleves * temps)} ÷ {minutes} = {maxi[2]}, donc {maxi[2]} lanternes.\n\n"
                 f"**L'équipe est limitée par {limite} : {fait} lanternes.**"),
                ("Feuilles restantes", reste, "feuilles", "R",
                 f"{fait} lanternes (réponse 3) : {utilisables} − {fait} × {feuilles} = {reste} feuilles."),
                ("Élèves supplémentaires", besoin - eleves, "élèves", "L",
                 f"En {_duree(temps)}, un élève fabrique {temps} ÷ {minutes} = {chacun} lanternes.\n\n"
                 f"{_division(cible, chacun)}.{arrondi}\n\n"
                 f"**{besoin} − {eleves} = {besoin - eleves} élèves supplémentaires.**")])
    return _tirer("P9-M36", seed, tirage)


# --- F1 : quantité à retrouver -----------------------------------------------------

def generer_modele_p9_m37(seed=None):
    """Remonter une suite d'événements, puis corriger deux données."""
    def tirage(rng):
        moitie, livraison = rng.randint(40, 120), rng.randint(20, 60)
        vendus = rng.randint(25, 90)
        reste = moitie + livraison - vendus
        vraie, rendus = rng.randint(20, 75), rng.randint(3, 12)
        avant2 = reste - rendus + vendus
        soir2 = avant2 - vraie
        if not 30 <= reste <= 110 or abs(vraie - livraison) < 5 or soir2 < 20 or soir2 == moitie:
            return None
        avant = reste + vendus
        return dict(
            titre="Le stock de la librairie",
            intro=[f"Lundi, une librairie vend la moitié de ses mangas. Mardi matin, elle en reçoit "
                   f"{livraison}. Mercredi, elle en vend {vendus}. Mercredi soir, il lui en reste {reste}."],
            questions=["Combien de mangas avait-elle juste avant les ventes de mercredi ?",
                       "Combien de mangas avait-elle lundi soir ?",
                       "Combien de mangas avait-elle lundi matin, avant les ventes ?",
                       "Combien de mangas a-t-elle vendus en tout ?",
                       "Combien de mangas la librairie avait-elle réellement lundi matin ?"],
            defi=f"le registre contenait deux erreurs. La livraison de mardi était de {vraie} mangas, et non de "
                 f"{livraison}. De plus, les {reste} mangas de mercredi soir comptent {rendus} mangas rapportés "
                 "par des clients après les ventes.",
            reponses=[
                ("Mangas avant les ventes de mercredi", avant, "mangas", "R",
                 f"On remonte dans le temps : on remet les mangas vendus.\n\n{reste} + {vendus} = {avant} mangas."),
                ("Mangas lundi soir", moitie, "mangas", "R",
                 f"On enlève la livraison de mardi : {avant} − {livraison} = {moitie} mangas."),
                ("Mangas lundi matin", 2 * moitie, "mangas", "Q",
                 f"Lundi soir, il restait la moitié du stock (réponse 2) : {moitie} × 2 = {2 * moitie} mangas."),
                ("Mangas vendus en tout", moitie + vendus, "mangas", "Q",
                 f"Lundi, elle vend l'autre moitié, soit {moitie} mangas. Mercredi, elle en vend {vendus}.\n\n"
                 f"{moitie} + {vendus} = {moitie + vendus} mangas."),
                ("Vrai stock de lundi matin", 2 * soir2, "mangas", "R",
                 f"Sans les mangas rapportés : {reste} − {rendus} = {reste - rendus}.\n\n"
                 f"Avant les ventes de mercredi : {reste - rendus} + {vendus} = {avant2}.\n\n"
                 f"Avant la vraie livraison : {avant2} − {vraie} = {soir2}.\n\n"
                 f"**Lundi matin : {soir2} × 2 = {2 * soir2} mangas.**")])
    return _tirer("P9-M37", seed, tirage)


def generer_modele_p9_m38(seed=None):
    """Partage inégal : se ramener à des parts égales."""
    mots = {2: "le double", 3: "le triple", 4: "le quadruple"}

    def tirage(rng):
        rouge, plus = rng.randint(30, 90), rng.randint(10, 40)
        fois, fois2 = rng.sample((2, 3, 4), 2)
        rouge2, moins = rng.randint(40, 95), rng.randint(10, 35)
        total, total2 = (2 + fois) * rouge + plus, (2 + fois2) * rouge2 - moins
        if rouge == rouge2 or max(total, total2) > 500:
            return None
        parts, parts2 = 2 + fois, 2 + fois2
        return dict(
            titre="La récolte de pommes",
            intro=[f"Trois équipes récoltent ensemble {total} kg de pommes. L'équipe bleue récolte {plus} kg de "
                   f"plus que l'équipe rouge. L'équipe verte récolte {mots[fois]} de l'équipe rouge."],
            questions=["Quelle serait la récolte totale si l'équipe bleue avait récolté autant que l'équipe rouge ?",
                       "Combien de kilogrammes l'équipe rouge a-t-elle récoltés ?",
                       "Combien de kilogrammes l'équipe bleue a-t-elle récoltés ?",
                       "Combien de kilogrammes l'équipe verte a-t-elle récoltés ?",
                       "Combien de kilogrammes l'équipe verte récolte-t-elle cette semaine-là ?"],
            defi=f"la semaine suivante, la récolte totale est de {total2} kg. L'équipe verte récolte "
                 f"{mots[fois2]} de l'équipe rouge, et l'équipe bleue {moins} kg de moins que l'équipe rouge.",
            reponses=[
                ("Récolte totale sans le supplément", total - plus, "kg", "Q",
                 f"On enlève les {plus} kg de plus de l'équipe bleue : {total} − {plus} = {total - plus} kg."),
                ("Récolte de l'équipe rouge", rouge, "kg", "L",
                 f"On compte en parts égales : 1 part pour la rouge, 1 pour la bleue et {fois} pour la verte, "
                 f"soit {parts} parts.\n\n{total - plus} kg (réponse 1) : {total - plus} ÷ {parts} = {rouge} kg."),
                ("Récolte de l'équipe bleue", rouge + plus, "kg", "Q", f"{rouge} + {plus} = {rouge + plus} kg."),
                ("Récolte de l'équipe verte", fois * rouge, "kg", "Q",
                 f"{fois} × {rouge} = {fois * rouge} kg.\n\n"
                 f"Vérification : {rouge} + {rouge + plus} + {fois * rouge} = {total} kg."),
                ("Nouvelle récolte de l'équipe verte", fois2 * rouge2, "kg", "L",
                 f"Si la bleue avait récolté autant que la rouge, le total serait {total2} + {moins} = {total2 + moins} kg.\n\n"
                 f"Cela fait 1 + 1 + {fois2} = {parts2} parts égales : {total2 + moins} ÷ {parts2} = {rouge2} kg pour la rouge.\n\n"
                 f"**Équipe verte : {fois2} × {rouge2} = {fois2 * rouge2} kg.**")])
    return _tirer("P9-M38", seed, tirage)


GENERATEURS = tuple(globals()[f"generer_modele_p9_m{i}"] for i in range(26, 39))
