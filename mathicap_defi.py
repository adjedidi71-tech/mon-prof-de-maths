"""Défi de passage, chapitre 1, niveaux 1 à 5 (validé par Amor le 22/12/2026).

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

import banque_n1_n6 as b
import banque_n1_competences as b1
import banque_n2_competences as b2

CHAPITRE = "1. Opérations"
NIVEAUX = (1, 2, 3, 4, 5)
MARQUEUR = "mathicap_defi_v1"
PARTIE_DEFI = "Défi de passage"
SEUIL = 0.8
QUESTIONS_PAR_PARTIE = 2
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


def composer_defi(niveau, sac=None, deja_vues=None):
    """Exercice unique du Défi de passage du `niveau` (1 à 5), ou None."""
    if niveau not in NIVEAUX:
        return None
    sac = {} if sac is None else sac
    vues = set(deja_vues or ())
    morceaux = []
    if niveau in (1, 2):
        banque = b1 if niveau == 1 else b2
        repertoire = b1.COMPETENCES_N1 if niveau == 1 else b2.COMPETENCES_N2
        for code, fiche in repertoire.items():
            choix = _choisir(lambda c=code: banque.generer_competence(c, sac),
                             1, vues, fiche["partie"])
            if choix is None:
                return None
            morceaux += choix
        consigne = CONSIGNES[niveau]
    else:
        from mathicap_adaptatif import PARTIES_CHAPITRE_1
        for partie in PARTIES_CHAPITRE_1:
            choix = _choisir(lambda p=partie: b.generer(p, niveau, sac),
                             QUESTIONS_PAR_PARTIE, vues, partie)
            if choix is None:
                return None
            morceaux += choix
        consigne = CONSIGNE_N3_N5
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
        "id": f"DEFI-N{niveau}",
        "enonce": consigne + "\n\n" + "\n\n".join(lignes),
        "correction": "\n\n".join(corrections),
        "reponse_attendue": None,
        "champs_reponse": champs,
        "mathicap_gabarits": gabarits,
        "mathicap_chapitre": CHAPITRE,
        "mathicap_niveau": niveau,
        "mathicap_partie": PARTIE_DEFI,
        MARQUEUR: {"version": 1},
    }


MARQUEUR_ENTRAINEMENT = "mathicap_defi_entrainement_v1"
SEUIL_EXERCICE_ENTRAINEMENT = 0.75  # 3 bonnes réponses sur 4


def entrainement_sur(niveau, notions, sac=None, deja_vues=None, maximum=5,
                     defi_reussi=False, obligatoires=()):
    """Série d'entraînement sur les notions ratées du Défi (5 exercices au plus).

    `notions` : libellés d'opérations (N1-N2) ou noms de sous-chapitres (N3-N5).
    """
    sac = {} if sac is None else sac
    vues = set(deja_vues or ())
    exercices = []
    if niveau in (1, 2):
        banque = b1 if niveau == 1 else b2
        repertoire = b1.COMPETENCES_N1 if niveau == 1 else b2.COMPETENCES_N2
        par_libelle = {f["libelle"]: code for code, f in repertoire.items()}
        for nom in list(notions)[:maximum]:
            code = par_libelle.get(nom)
            if code:
                exercice = b.sans_repetition(
                    lambda c=code: banque.generer_competence(c, sac), vues)
                exercice["_mc_notion_entrainement"] = nom
                exercices.append(exercice)
    elif niveau in NIVEAUX:
        from mathicap_adaptatif import PARTIES_CHAPITRE_1
        for nom in list(notions)[:maximum]:
            if nom in PARTIES_CHAPITRE_1:
                exercice = b.sans_repetition(lambda p=nom: b.generer(p, niveau, sac), vues)
                exercice.setdefault("mathicap_partie", nom)
                exercice["_mc_notion_entrainement"] = nom
                exercices.append(exercice)
    for exercice in exercices:
        exercice.setdefault("mathicap_chapitre", CHAPITRE)
        exercice.setdefault("mathicap_niveau", niveau)
        exercice[MARQUEUR_ENTRAINEMENT] = {
            "version": 1, "niveau": niveau, "defi_reussi": bool(defi_reussi),
            "notions": list(notions)[:maximum],
            "notion": exercice.pop("_mc_notion_entrainement", None),
            "obligatoires": [n for n in obligatoires if n in notions]}
    return exercices


def fin_entrainement(exercices, statuts_par_exercice):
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
    for rang, (exercice, s) in enumerate(zip(exercices, statuts_par_exercice)):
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
        else:
            message = (f"Bravo, tu as progressé sur {notions}. Retente ta chance "
                       f"demain avec un nouveau Défi niveau {niveau}.")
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
    else:
        message = (f"Pas encore sur {revoir}. Relis la correction et le cours, puis "
                   "refais un exercice dessus. Retente ta chance demain avec un "
                   f"nouveau Défi niveau {niveau}.")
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
    if niveau in (1, 2) and isinstance(code, str):
        repertoire = b1.COMPETENCES_N1 if niveau == 1 else b2.COMPETENCES_N2
        fiche = repertoire.get(code)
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

def _operation_et_partie(niveau, nom):
    if niveau in (1, 2):
        repertoire = b1.COMPETENCES_N1 if niveau == 1 else b2.COMPETENCES_N2
        for code, fiche in repertoire.items():
            if fiche["libelle"] == nom:
                return code.split("-", 1)[1], fiche["partie"]
    return None, nom


def meme_notion(niveau_a, nom_a, niveau_b, nom_b):
    operation_a, partie_a = _operation_et_partie(niveau_a, nom_a)
    operation_b, partie_b = _operation_et_partie(niveau_b, nom_b)
    if operation_a and operation_b:
        return operation_a == operation_b
    return partie_a == partie_b


def historique(series):
    """Défis et exercices d'entraînement évalués, du plus ancien au plus récent.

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
        for rang, exercice in enumerate(exercices, 1):
            if not isinstance(exercice, dict):
                continue
            defi = est_defi(exercice)
            info = exercice.get(MARQUEUR_ENTRAINEMENT)
            if not defi and not isinstance(info, dict):
                continue
            fiche = premieres.get(str(rang))
            champs = fiche.get("champs") if isinstance(fiche, dict) else None
            repartition = (repartition_avant_correction(exercice, champs)
                           if isinstance(champs, dict) else None)
            if not repartition:
                continue
            statuts = [bool(x) for x in repartition]
            niveau = exercice.get("mathicap_niveau")
            commun = {"niveau": niveau, "date": date, "code": serie.get("code_reprise")}
            if defi:
                r = resultat(exercice, statuts)
                sortie.append(dict(commun, type="defi", reussi=r["reussi"], ratees=r["ratees"]))
            else:
                notion = info.get("notion")
                liste = info.get("notions") or []
                if not notion and len(liste) == len(exercices):
                    notion = liste[rang - 1]
                if notion:
                    sortie.append(dict(
                        commun, type="entrainement", notion=notion,
                        reussi=sum(statuts) >= SEUIL_EXERCICE_ENTRAINEMENT * len(statuts)))
    return sorted(sortie, key=lambda e: e["date"])


def _entraine_entre(histo, niveau, nom, debut, fin):
    return any(e["type"] == "entrainement" and e["reussi"]
               and debut < e["date"] and (fin is None or e["date"] < fin)
               and meme_notion(e["niveau"], e["notion"], niveau, nom)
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
            if not any(meme_notion(d["niveau"], r, niveau, nom) for r in d["ratees"]):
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
    return (f"Défi niveau {g['niveau']} réussi : {d.get('bonnes')}/{d.get('total')}. "
            + message_deux_fois(g["niveau"], restantes))
