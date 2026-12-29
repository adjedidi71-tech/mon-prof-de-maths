"""Défi de passage, niveaux 1 à 5 (nombres du chapitre 1 ; validé par Amor le 22/12/2026).

Une série courte avec UNE question par notion :
- N1 : 10 questions, une par opération ;
- N2 : 11 questions, une par opération (Distributivité comprise) ;
- N3 à N5 : 10 questions, 2 par sous-chapitre.
Les questions sont prises dans les modèles existants (aucun nouvel
exercice), avec des valeurs jamais posées à l'élève quand c'est possible.

Règles (choix 1a, 2a, 3a, 4a) : réussi à 80 % des questions ; un Défi par
niveau et par jour ; la correction n'est visible qu'après « Vérifier mes
réponses ». Un Défi réussi donne le conseil « niveau suivant ».
"""

import random
import re
from copy import deepcopy

import mathicap_chapitres as chapitres

CHAPITRE = chapitres.CHAPITRE_1
NIVEAUX = (1, 2, 3, 4, 5)
MARQUEUR = "mathicap_defi_v1"
PARTIE_DEFI = "Défi de passage"
SEUIL = 0.8
CONSIGNES = {
    1: "Calcule, ou donne le nombre demandé :",
    2: "Calcule, complète, ou donne le nombre demandé :",
}
CONSIGNE_N3_N5 = "Calcule, complète ou réponds :"
_NUMERO = re.compile(r"^\s*(\d+)\.\s*")


def est_defi(exercice):
    return isinstance(exercice, dict) and bool(exercice.get(MARQUEUR))


def _questions(exercice):
    """[(ligne d'énoncé, paragraphe de correction, champs)] dans l'ordre."""
    lignes = str(exercice.get("enonce", "")).split("\n\n")[1:]
    paragraphes = str(exercice.get("correction", "")).split("\n\n")
    champs = [c for c in exercice.get("champs_reponse") or [] if isinstance(c, dict)]
    numeros = sorted({c.get("question") for c in champs if type(c.get("question")) is int})
    if not (len(lignes) == len(paragraphes) == len(numeros)):
        return None
    sortie = []
    for numero, ligne, paragraphe in zip(numeros, lignes, paragraphes):
        if not _NUMERO.match(ligne) or not _NUMERO.match(paragraphe) or "\n" in ligne:
            return None
        sortie.append((_NUMERO.sub("", ligne, count=1).strip(),
                       _NUMERO.sub("", paragraphe, count=1).strip(),
                       [c for c in champs if c.get("question") == numero]))
    return sortie


def _choisir(fabrique, combien, deja_vues, partie, essais=30):
    """`combien` questions d'exercices produits par `fabrique`, sans question
    déjà posée et sans question « à trou » en N1-N2 (la consigne commune ne
    dirait pas quoi compléter)."""
    meilleures = []
    for _ in range(essais):
        exercice = fabrique()
        questions = _questions(exercice) or []
        neuves = [q for q in questions
                  if q[0] not in deja_vues
                  and not any(str(c.get("gabarit", "")).endswith("-T") for c in q[2])]
        random.shuffle(neuves)
        if len(neuves) >= combien:
            meilleures = neuves[:combien]
            break
        if len(neuves) > len(meilleures):
            meilleures = neuves
    if len(meilleures) < combien:
        return None
    for q in meilleures:
        deja_vues.add(q[0])
    return [(q, partie) for q in meilleures]


def questions_du_defi(niveau, chapitre=CHAPITRE):
    """(nombre de questions, bonnes réponses demandées)."""
    fiche = chapitres.CHAPITRES[chapitre]
    total = (len(fiche.competences[niveau]) if niveau in (1, 2)
             else fiche.questions_defi_par_partie * len(fiche.parties))
    return total, next(n for n in range(total + 1) if n >= SEUIL * total)


def composer_defi(niveau, sac=None, deja_vues=None, chapitre=CHAPITRE):
    """Exercice unique du Défi de passage du `niveau` (1 à 5), ou None."""
    ch = chapitres.CHAPITRES.get(chapitre)
    if ch is None or niveau not in NIVEAUX:
        return None
    sac = {} if sac is None else sac
    vues = set(deja_vues or ())
    morceaux = []
    if niveau in (1, 2):
        for code, fiche in ch.competences[niveau].items():
            choix = _choisir(lambda c=code: ch.generer_competence(niveau, c, sac),
                             1, vues, fiche["partie"])
            if choix is None:
                return None
            morceaux += choix
        consigne = CONSIGNES[niveau]
    else:
        for partie in ch.parties:
            choix = _choisir(lambda p=partie: ch.generer(p, niveau, sac),
                             ch.questions_defi_par_partie, vues, partie)
            if choix is None:
                return None
            morceaux += choix
        consigne = CONSIGNE_N3_N5
    exercice = assembler(morceaux, consigne, niveau, chapitre)
    exercice.update({
        "id": f"DEFI-N{niveau}",
        "mathicap_partie": PARTIE_DEFI,
        MARQUEUR: {"version": 1},
    })
    return exercice


def assembler(morceaux, consigne, niveau, chapitre=CHAPITRE):
    """Exercice à questions numérotées 1..n à partir de questions prises dans
    d'autres exercices : [((ligne, correction, champs), notion)].
    Chaque case garde sa notion (champ `mathicap_partie`, et `competence`
    en N1-N2) pour un diagnostic question par question."""
    lignes, corrections, champs, gabarits = [], [], [], []
    for i, ((ligne, correction, champs_source), partie) in enumerate(morceaux, 1):
        lignes.append(f"{i}. {ligne}")
        corrections.append(f"{i}. {correction}")
        for champ in champs_source:
            nouveau = deepcopy(champ)
            suffixe = ""
            for fin in ("_quotient", "_reste"):
                if str(champ.get("id", "")).endswith(fin):
                    suffixe = fin
            nouveau["id"] = f"calcul_{i}{suffixe}"
            nouveau["question"] = i
            if champ.get("jumelle"):
                nouveau["jumelle"] = f"calcul_{i}"
            if "libelle" in nouveau and suffixe:
                nouveau["libelle"] = ("Quotient" if suffixe == "_quotient" else "Reste") \
                    + f" du calcul {i}"
            elif isinstance(nouveau.get("libelle"), str):
                # Le numéro du modèle d'origine (« calcul 3 ») devient celui
                # de la question du Défi (audit du 23/12).
                nouveau["libelle"] = re.sub(r"\d+\s*$", str(i), nouveau["libelle"])
            nouveau["mathicap_partie"] = partie
            champs.append(nouveau)
            if champ.get("gabarit"):
                gabarits.append(champ["gabarit"])
    return {
        "enonce": consigne + "\n\n" + "\n\n".join(lignes),
        "correction": "\n\n".join(corrections),
        "reponse_attendue": None,
        "champs_reponse": champs,
        "mathicap_gabarits": gabarits,
        "mathicap_chapitre": chapitre,
        "mathicap_niveau": niveau,
    }


MARQUEUR_ENTRAINEMENT = "mathicap_defi_entrainement_v1"
SEUIL_EXERCICE_ENTRAINEMENT = 0.75  # 3 bonnes réponses sur 4


def entrainement_sur(niveau, notions, sac=None, deja_vues=None, maximum=5,
                     defi_reussi=False, obligatoires=(), score=None, chapitre=CHAPITRE):
    """Série d'entraînement sur les notions ratées du Défi.

    Exercices mélangés (demande d'Amor du 24/12/2026) : `maximum` exercices
    au plus, un par notion, dont les 4 questions portent sur les notions
    ratées à tour de rôle. Avec 5 notions ou moins, chaque notion a ainsi
    4 questions ; elle est réussie avec au moins 3 bonnes réponses sur 4.
    `notions` : libellés d'opérations (N1-N2) ou noms de sous-chapitres (N3-N5).
    """
    import mathicap_melange as mel
    connues = dict(mel.notions_du_niveau(niveau, chapitre)) if niveau in NIVEAUX else {}
    liste = [n for n in dict.fromkeys(notions or []) if n in connues]
    if not liste:
        return []
    nombre = max(1, min(len(liste), maximum))
    exercices = mel.exercices_cibles(niveau, liste, nombre, sac,
                                     set(deja_vues or ()), chapitre)
    for exercice in exercices:
        exercice.setdefault("mathicap_chapitre", chapitre)
        exercice.setdefault("mathicap_niveau", niveau)
        exercice[mel.MARQUEUR].pop("cible", None)
        exercice[MARQUEUR_ENTRAINEMENT] = {
            "version": 2, "melange": True, "niveau": niveau,
            "defi_reussi": bool(defi_reussi), "notions": liste, "notion": None,
            "obligatoires": [n for n in obligatoires if n in liste]}
        if score and not defi_reussi:
            # Score du Défi raté : au moins 60 % → le Défi peut être rattrapé
            # par l'entraînement (validé par Amor le 23/12/2026).
            exercice[MARQUEUR_ENTRAINEMENT]["defi_bonnes"] = int(score[0])
            exercice[MARQUEUR_ENTRAINEMENT]["defi_total"] = int(score[1])
    return exercices


def notions_des_questions(exercice):
    """Notion de chaque question (dans l'ordre), d'après ses cases."""
    niveau = exercice.get("mathicap_niveau")
    champs = [c for c in exercice.get("champs_reponse") or []
              if isinstance(c, dict) and c.get("type") != "texte_libre"]
    numeros = sorted({c.get("question") for c in champs if type(c.get("question")) is int})
    sortie = []
    for numero in numeros:
        champ = next(c for c in champs if c.get("question") == numero)
        sortie.append(_notion_du_champ(champ, exercice) if niveau in NIVEAUX else None)
    return sortie


def reussite_par_notion(exercices, statuts_par_exercice):
    """{notion: [bonnes, total]} sur les questions d'exercices mélangés."""
    bilan = {}
    for exercice, statuts in zip(exercices, statuts_par_exercice):
        for nom, statut in zip(notions_des_questions(exercice), statuts or []):
            if nom:
                b_t = bilan.setdefault(nom, [0, 0])
                b_t[0] += bool(statut)
                b_t[1] += 1
    return bilan


def notion_reussie(bonnes, total):
    return total > 0 and bonnes >= SEUIL_EXERCICE_ENTRAINEMENT * total


SEUIL_RATTRAPAGE = 0.6  # Défi raté à 60 % au moins : rattrapable


def rattrapable(bonnes, total):
    return bool(total) and bonnes < SEUIL * total and bonnes >= SEUIL_RATTRAPAGE * total


def _rattrapable_info(info):
    try:
        return rattrapable(int(info.get("defi_bonnes")), int(info.get("defi_total")))
    except (TypeError, ValueError):
        return False


def _jour_paris(date):
    """'2026-12-24T09:10:00+00:00' -> '2026-12-24' (heure française)."""
    from datetime import datetime
    from zoneinfo import ZoneInfo
    texte = str(date or "")
    try:
        moment = datetime.fromisoformat(texte.replace("Z", "+00:00"))
    except ValueError:
        return texte[:10]
    if moment.tzinfo is None:
        return moment.date().isoformat()
    return moment.astimezone(ZoneInfo("Europe/Paris")).date().isoformat()


def aujourdhui_paris():
    from datetime import datetime
    from zoneinfo import ZoneInfo
    return datetime.now(ZoneInfo("Europe/Paris")).date().isoformat()


def phrase_nouveau_defi(niveau, defi_aujourdhui=True):
    """Phrase commune à la page Exercices et à Mes séries / Ma progression
    (test d'Amor du 24/12 : « demain » ou « dès maintenant » selon le jour)."""
    quand = "demain" if defi_aujourdhui else "dès maintenant"
    return (f"Pour valider le niveau, réussis un nouveau Défi niveau {niveau}, "
            f"disponible {quand}.")


def phrase_series_suffisent(niveau):
    return (f"Tes séries d'exercices suffisent déjà pour passer au niveau {niveau + 1} : "
            "un nouveau Défi n'est pas nécessaire.")


def raison_sous_60(bonnes, total):
    return (f"Ton Défi ({bonnes}/{total}) était sous 60 %, donc l'entraînement "
            "ne suffit pas.")


def fin_entrainement(exercices, statuts_par_exercice, defi_aujourdhui=True):
    """Bilan de fin d'une série d'entraînement après un Défi, ou None.

    Rendu quand chaque exercice de la série est évalué (premières réponses).
    `statuts_par_exercice` : liste (None si pas encore évalué) de listes
    True/False par question. Un exercice est réussi avec au moins 3 bonnes
    réponses sur 4. Retourne {"reussi": bool, "message": str,
    "a_revoir": [notions]}.
    """
    if not exercices or not all(isinstance(e, dict) and e.get(MARQUEUR_ENTRAINEMENT)
                                for e in exercices):
        return None
    if len(statuts_par_exercice) != len(exercices) or any(
            not s for s in statuts_par_exercice):
        return None
    info = exercices[0][MARQUEUR_ENTRAINEMENT]
    niveau = info.get("niveau")
    liste = info.get("notions") or []

    def notion_de(rang, exercice):
        nom = exercice[MARQUEUR_ENTRAINEMENT].get("notion")
        if nom:
            return nom
        return liste[rang] if len(liste) == len(exercices) else None

    a_revoir = []
    if info.get("melange"):
        bilan = reussite_par_notion(exercices, statuts_par_exercice)
        a_revoir = [n for n in liste if not notion_reussie(*bilan.get(n, (0, 0)))]
    for rang, (exercice, s) in enumerate(zip(exercices, statuts_par_exercice)):
        if info.get("melange"):
            break
        if sum(map(bool, s)) < SEUIL_EXERCICE_ENTRAINEMENT * len(s):
            nom = notion_de(rang, exercice)
            if nom and nom not in a_revoir:
                a_revoir.append(nom)
            elif not nom and "cette notion" not in a_revoir:
                a_revoir.append("cette notion")
    notions = ", ".join(f"« {n} »" for n in liste)
    if not a_revoir:
        if info.get("defi_reussi"):
            message = (f"Bravo, tu as retravaillé {notions}. Ton Défi niveau {niveau} "
                       f"est confirmé : tu peux passer au niveau {niveau + 1}.")
        elif _rattrapable_info(info):
            message = (f"Bravo, tu as rattrapé {notions}. Ton niveau {niveau} est "
                       f"validé : tu peux passer au niveau {niveau + 1}.")
        else:
            message = (f"Bravo, tu as réussi l'entraînement sur {notions}. "
                       + (raison_sous_60(info["defi_bonnes"], info["defi_total"]) + " "
                          if info.get("defi_bonnes") is not None else "")
                       + phrase_nouveau_defi(niveau, defi_aujourdhui))
        return {"reussi": True, "message": message, "a_revoir": [], "obligatoires": []}
    revoir = ", ".join(n if n == "cette notion" else f"« {n} »" for n in a_revoir)
    manquees = [n for n in info.get("obligatoires") or [] if n in a_revoir]
    if info.get("defi_reussi") and manquees:
        noms = ", ".join(f"« {n} »" for n in manquees)
        message = (f"Pas encore sur {noms}. Cette notion a été ratée à deux Défis : "
                   "relis la correction et le cours, puis refais un entraînement "
                   f"dessus pour valider ton passage au niveau {niveau + 1}.")
        return {"reussi": False, "message": message, "a_revoir": a_revoir,
                "obligatoires": manquees}
    if info.get("defi_reussi"):
        message = (f"Ton Défi niveau {niveau} reste réussi : tu peux passer au niveau "
                   f"{niveau + 1}. {revoir} "
                   f"{'demande' if len(a_revoir) == 1 else 'demandent'} encore un "
                   "peu de travail : relis la correction et le cours, puis refais un "
                   "exercice dessus quand tu veux.")
    elif _rattrapable_info(info):
        message = (f"Pas encore sur {revoir}. Relis la correction et le cours, puis "
                   "refais un entraînement dessus : s'il est réussi, ton niveau "
                   f"{niveau} sera validé.")
        return {"reussi": False, "message": message, "a_revoir": a_revoir,
                "obligatoires": [], "rattrapage": True}
    else:
        message = (f"Pas encore sur {revoir}. Relis la correction et le cours, puis "
                   "refais un entraînement dessus. "
                   + phrase_nouveau_defi(niveau, defi_aujourdhui))
    return {"reussi": False, "message": message, "a_revoir": a_revoir, "obligatoires": []}


def message_entrainement(exercices, statuts_par_exercice):
    """Message de fin d'entraînement réussi (chaque exercice à 3/4 au moins), ou None."""
    fin = fin_entrainement(exercices, statuts_par_exercice)
    return fin["message"] if fin and fin["reussi"] else None


def resultat(exercice, statuts_questions):
    """Bilan d'un Défi : {"bonnes", "total", "reussi", "ratees": [notions]}.

    `statuts_questions` : True/False par question, dans l'ordre (cases
    jumelles déjà regroupées).
    """
    notions = {}
    for champ in exercice.get("champs_reponse") or []:
        notions.setdefault(champ.get("question"), _notion_du_champ(champ, exercice))
    ordre = sorted(n for n in notions if type(n) is int)
    total = len(ordre)
    bonnes = sum(bool(s) for s in statuts_questions[:total])
    ratees = []
    for numero, statut in zip(ordre, statuts_questions):
        if not statut and notions[numero] not in ratees:
            ratees.append(notions[numero])
    return {"bonnes": bonnes, "total": total,
            "reussi": total > 0 and bonnes >= SEUIL * total, "ratees": ratees}


def _notion_du_champ(champ, exercice):
    niveau = exercice.get("mathicap_niveau")
    code = champ.get("competence")
    if niveau in (1, 2):
        fiche = chapitres.competence(code)
        if fiche:
            return fiche["libelle"]
    return champ.get("mathicap_partie")


# ---------------------------------------------------------------------------
# Notion ratée à deux Défis réussis (Amor, 22/12/2026, choix 1a 2a 3a)
# ---------------------------------------------------------------------------
# 1a : entre N1 et N2, même opération (code N1-MLT = N2-MLT) ; dès qu'un des
#      deux Défis est en N3-N5, même sous-chapitre.
# 2a : le passage n'est conseillé qu'après un entraînement réussi sur cette
#      notion (aucun blocage de navigation).
# 3a : un entraînement réussi (3/4 au moins) sur la notion entre les deux
#      Défis efface l'échec du premier.

def _operation_et_partie(niveau, nom, chapitre=CHAPITRE):
    if niveau in (1, 2):
        for code, fiche in chapitres.CHAPITRES[chapitre].competences[niveau].items():
            if fiche["libelle"] == nom:
                return code.split("-", 1)[1], fiche["partie"]
    return None, nom


def meme_notion(niveau_a, nom_a, niveau_b, nom_b, chapitre=CHAPITRE):
    operation_a, partie_a = _operation_et_partie(niveau_a, nom_a, chapitre)
    operation_b, partie_b = _operation_et_partie(niveau_b, nom_b, chapitre)
    if operation_a and operation_b:
        return operation_a == operation_b
    return partie_a == partie_b


def historique(series, chapitre=CHAPITRE):
    """Défis et exercices d'entraînement évalués du chapitre, du plus ancien au
    plus récent. Les fonctions ci-dessous raisonnent sur un seul chapitre.

    `series` : lignes de series_exercices (exercices, reponses, created_at,
    code_reprise). Résultats comptés sur les premières réponses (règle N1-N5).
    """
    from mathicap_tableau_bilan import CLE_PREMIERES_REPONSES, repartition_avant_correction
    sortie = []
    for serie in series or []:
        if not isinstance(serie, dict):
            continue
        exercices = serie.get("exercices") if isinstance(serie.get("exercices"), list) else []
        reponses = serie.get("reponses") if isinstance(serie.get("reponses"), dict) else {}
        premieres = reponses.get(CLE_PREMIERES_REPONSES)
        premieres = premieres if isinstance(premieres, dict) else {}
        date = str(serie.get("created_at") or "")
        melanges = []  # entraînement mélangé : bilan par notion sur la série
        for rang, exercice in enumerate(exercices, 1):
            if not isinstance(exercice, dict):
                continue
            defi = est_defi(exercice)
            info = exercice.get(MARQUEUR_ENTRAINEMENT)
            if not defi and not isinstance(info, dict):
                continue
            if exercice.get("mathicap_chapitre", CHAPITRE) != chapitre:
                continue
            fiche = premieres.get(str(rang))
            champs = fiche.get("champs") if isinstance(fiche, dict) else None
            repartition = (repartition_avant_correction(exercice, champs)
                           if isinstance(champs, dict) else None)
            if not repartition:
                continue
            statuts = [bool(x) for x in repartition]
            niveau = exercice.get("mathicap_niveau")
            commun = {"niveau": niveau, "date": date, "code": serie.get("code_reprise"),
                      "chapitre": chapitre}
            if defi:
                r = resultat(exercice, statuts)
                sortie.append(dict(commun, type="defi", reussi=r["reussi"], ratees=r["ratees"],
                                   bonnes=r["bonnes"], total=r["total"]))
            elif info.get("melange"):
                melanges.append((exercice, statuts))
            else:
                notion = info.get("notion")
                liste = info.get("notions") or []
                if not notion and len(liste) == len(exercices):
                    notion = liste[rang - 1]
                if notion:
                    sortie.append(dict(
                        commun, type="entrainement", notion=notion,
                        reussi=sum(statuts) >= SEUIL_EXERCICE_ENTRAINEMENT * len(statuts)))
        a_melanger = [e for e in exercices if isinstance(e, dict)
                      and isinstance(e.get(MARQUEUR_ENTRAINEMENT), dict)
                      and e[MARQUEUR_ENTRAINEMENT].get("melange")]
        if melanges and len(melanges) == len(a_melanger):
            # Toute la série vérifiée : une notion est réussie avec au moins
            # 3/4 de ses questions (demande d'Amor du 24/12/2026).
            bilan = reussite_par_notion([e for e, _ in melanges], [s for _, s in melanges])
            niveau = melanges[0][0].get("mathicap_niveau")
            for nom, (bonnes, total) in bilan.items():
                sortie.append({"niveau": niveau, "date": date, "code": serie.get("code_reprise"),
                               "chapitre": chapitre,
                               "type": "entrainement", "notion": nom,
                               "reussi": notion_reussie(bonnes, total)})
    return sorted(sortie, key=lambda e: e["date"])


def _entraine_entre(histo, niveau, nom, debut, fin):
    return any(e["type"] == "entrainement" and e["reussi"]
               and debut < e["date"] and (fin is None or e["date"] < fin)
               and meme_notion(e["niveau"], e["notion"], niveau, nom,
                               e.get("chapitre", CHAPITRE))
               for e in histo)


def ratees_deux_fois(histo, niveau, ratees, date=None):
    """Notions ratées à ce Défi réussi (niveau, date) déjà ratées à un Défi
    réussi d'un niveau inférieur, sans entraînement réussi entre les deux."""
    sortie = []
    for nom in ratees:
        for d in histo:
            if (d["type"] != "defi" or not d["reussi"] or type(d["niveau"]) is not int
                    or d["niveau"] >= niveau or (date and d["date"] >= date)):
                continue
            if not any(meme_notion(d["niveau"], r, niveau, nom, d.get("chapitre", CHAPITRE))
                       for r in d["ratees"]):
                continue
            if not _entraine_entre(histo, niveau, nom, d["date"], date):
                sortie.append(nom)
                break
    return sortie


def obligations(histo, niveau, ratees, date=None):
    """{"deux_fois": [...], "restantes": [...]} pour un Défi réussi : les
    notions restantes n'ont pas encore d'entraînement réussi après ce Défi."""
    deux_fois = ratees_deux_fois(histo, niveau, ratees, date)
    restantes = [nom for nom in deux_fois
                 if not _entraine_entre(histo, niveau, nom, date or "", None)]
    return {"deux_fois": deux_fois, "restantes": restantes}


def obligations_par_niveau(histo):
    """{niveau: notions restantes} d'après le dernier Défi de chaque niveau."""
    derniers = {}
    for e in histo:
        if e["type"] == "defi":
            derniers[e["niveau"]] = e
    sortie = {}
    for niveau, d in derniers.items():
        if d["reussi"] and d["ratees"]:
            restantes = obligations(histo, niveau, d["ratees"], d["date"])["restantes"]
            if restantes:
                sortie[niveau] = restantes
    return sortie


def historiques(series):
    """{chapitre: historique} : les chapitres ne se mélangent jamais."""
    return {nom: historique(series, nom) for nom in chapitres.CHAPITRES}


def suivi_par_chapitre(histos, jour=None):
    """{chapitre: {"obligations": {niveau: …}, "etats": {niveau: …}}}."""
    return {nom: {"obligations": obligations_par_niveau(histo),
                  "etats": etats_par_niveau(histo, jour)}
            for nom, histo in (histos or {}).items()}


def message_deux_fois(niveau, restantes):
    noms = ", ".join(f"« {n} »" for n in restantes)
    verbe = "est ratée" if len(restantes) == 1 else "sont ratées"
    return (f"Attention : {noms} {verbe} pour la 2e fois. Réussis l'entraînement "
            f"sur cette notion pour valider ton passage au niveau {niveau + 1}.")


def proposition_avec_obligations(g, proposition, obligations):
    """Conseil « Défi réussi » corrigé si une notion ratée à deux Défis attend
    encore son entraînement (même texte dans Mes séries et Mon profil)."""
    restantes = (obligations or {}).get(g.get("niveau"))
    if g.get("statut") != "defi_reussi" or not restantes:
        return proposition
    d = g.get("defi") or {}
    texte = (f"Défi niveau {g['niveau']} réussi : {d.get('bonnes')}/{d.get('total')}. "
             + message_deux_fois(g["niveau"], restantes))
    # Audit du 24/12 : les autres notions « à surveiller » restent nommées,
    # comme sur la page Exercices.
    import re
    partie = proposition.split("À surveiller : ", 1)
    autres = [n for n in re.findall(r"« ([^»]+) »", partie[1])
              if n not in restantes] if len(partie) == 2 else []
    if autres:
        texte += " À surveiller : " + ", ".join(f"« {n} »" for n in autres) + "."
    return texte


def etat_niveau(histo, niveau, jour=None):
    """État du dernier Défi d'un niveau (validé par Amor le 23/12/2026).

    {"dernier": Défi, "echecs": Défis ratés de suite, "restantes": notions
    ratées au dernier Défi sans exercice d'entraînement réussi (3/4) depuis,
    "rattrape": Défi raté à 60 % au moins puis toutes ses notions réussies
    à l'entraînement = niveau validé, "a_reussir": dès le 2e échec de suite,
    notions à réussir avant le prochain Défi} ou None sans Défi évalué.
    """
    defis = [e for e in histo or [] if e["type"] == "defi" and e["niveau"] == niveau]
    if not defis:
        return None
    dernier = defis[-1]
    echecs = 0
    for d in reversed(defis):
        if d["reussi"]:
            break
        echecs += 1
    # Seuls les entraînements de CE niveau comptent (passage local du 23/12 :
    # un entraînement N4 ne doit pas rouvrir le Défi N3).
    du_niveau = [e for e in histo or [] if e["niveau"] == niveau]
    restantes = [] if dernier["reussi"] else [
        nom for nom in dernier["ratees"]
        if not _entraine_entre(du_niveau, niveau, nom, dernier["date"], None)]
    rattrape = (not dernier["reussi"] and not restantes and bool(dernier["ratees"])
                and rattrapable(dernier.get("bonnes", 0), dernier.get("total", 0)))
    return {"dernier": dernier, "echecs": echecs, "restantes": restantes,
            "rattrape": rattrape,
            # Un Défi par jour : le prochain est pour demain s'il date d'aujourd'hui.
            "aujourdhui": _jour_paris(dernier.get("date")) == (jour or aujourdhui_paris()),
            "a_reussir": restantes if echecs >= 2 and not rattrape else []}


def etats_par_niveau(histo, jour=None):
    niveaux = {e["niveau"] for e in histo or [] if e["type"] == "defi"}
    jour = jour or aujourdhui_paris()
    return {n: etat_niveau(histo, n, jour) for n in niveaux}


def interpretation_niveau(g, interpretation, etats):
    """Sous le conseil (Mes séries et Ma progression, test d'Amor du 24/12) :
    sans série classique, pas de constat tiré des seuls entraînements."""
    etat = (etats or {}).get(g.get("niveau"))
    if (etat and not etat["dernier"]["reussi"] and not etat["rattrape"]
            and g.get("statut") != "defi_reussi" and not a_des_series_classiques(g)):
        return ("Ce conseil suit ton dernier Défi et tes entraînements : "
                "tu n'as pas encore fait de série d'exercices à ce niveau.")
    return interpretation


def a_des_series_classiques(g):
    """Exercices de séries (ni Défi ni entraînement après Défi) à ce niveau."""
    return any(not p.get("defi") and not p.get("apres_defi") for p in g.get("points") or [])


def message_trop_tot(restantes):
    noms = ", ".join(f"« {n} »" for n in restantes)
    return ("Ce Défi est encore un peu tôt. Ce n'est pas grave : entraîne-toi sur "
            f"{noms}, le Défi reviendra dès que tu "
            + ("l'auras réussie." if len(restantes) == 1 else "les auras réussies."))


def proposition_niveau(g, proposition, etats):
    """Conseil corrigé par le Défi rattrapé ou par la règle du 2e échec."""
    etat = (etats or {}).get(g.get("niveau"))
    if not etat or g.get("statut") == "defi_reussi":
        return proposition
    n = g["niveau"]
    d = etat["dernier"]
    if etat["rattrape"]:
        noms = ", ".join(f"« {x} »" for x in d["ratees"])
        return (f"Défi niveau {n} rattrapé : {d['bonnes']}/{d['total']}, puis "
                f"entraînement réussi sur {noms}. Ton niveau {n} est validé : "
                f"tu peux passer au niveau {n + 1}.")
    if d["reussi"]:
        return proposition
    # Test d'Amor du 24/12 : le conseil suit d'abord le Défi ; le taux des
    # séries n'est cité que si l'élève a fait des séries classiques.
    debut = proposition.split(f" Dernier Défi niveau {n} :")[0]
    quand = etat.get("aujourdhui", True)
    texte = f"Dernier Défi niveau {n} : {d['bonnes']}/{d['total']}. "
    suite = ""
    if etat["a_reussir"] and not rattrapable(d["bonnes"], d["total"]):
        texte += message_trop_tot(etat["a_reussir"])
        suite = (f" Tu peux aussi continuer les séries d'exercices du niveau {n} : "
                 "elles mènent elles aussi au niveau suivant.")
    elif etat["restantes"]:
        noms = ", ".join(f"« {x} »" for x in etat["restantes"])
        if rattrapable(d["bonnes"], d["total"]):
            texte += (f"Tu es tout près : réussis l'entraînement sur {noms} "
                      f"et ton niveau {n} sera validé.")
        else:
            texte += f"Entraîne-toi sur {noms}. " + phrase_nouveau_defi(n, quand)
    else:
        texte += ("Tu as réussi l'entraînement sur ses notions. "
                  + raison_sous_60(d["bonnes"], d["total"]) + " "
                  + phrase_nouveau_defi(n, quand))
    if a_des_series_classiques(g) and g.get("statut") == "encourageant" and debut:
        # Audit du 24/12 : deux chemins mènent au niveau suivant (séries ou
        # Défi). Si les séries suffisent déjà, le Défi raté ne l'empêche pas.
        return (debut + f" Ton dernier Défi niveau {n} : {d['bonnes']}/{d['total']}. "
                + phrase_series_suffisent(n))
    texte += suite
    if a_des_series_classiques(g) and debut:
        texte += " Avec tes séries d'exercices : " + debut[0].lower() + debut[1:]
    return texte
