"""MathiCap - analyse pédagogique prudente des premières réponses autonomes.

Lecture seule. Ne modifie ni note, ni série, ni historique Supabase.
Les champs d'une même question sont regroupés : une question est correcte
lorsque tous ses champs évaluables sont corrects. Les textes libres ne sont
jamais notés automatiquement et bloquent toute conclusion de maîtrise complète.
"""

from collections import defaultdict
from mathicap_competences import competences_par_question
from mathicap_saisie import groupes_questions

# Lot « diagnostic N1-N6 » (validé par Amor le 20/12/2026) :
# 20 questions autonomes au minimum avant un conseil (règle du 3/12) ;
# notions et opérations repérées sur TOUT l'historique du niveau (C1 b) ;
# faible = au moins 4 questions et au moins 50 % d'erreurs (C2 b) ;
# une notion faible empêche le conseil « niveau suivant » (C3 a).
MINIMUM_QUESTIONS_N1_N6 = 20
MINIMUM_QUESTIONS_NOTION_N1_N6 = 4
# Règle intermédiaire (Amor, 20/12/2026), N1-N5 seulement : une notion
# faible bloque le niveau suivant si l'échec est net (au moins 75 %
# d'erreurs, ex. 1/4) ou s'il se confirme sur au moins 8 questions ;
# sinon (ex. 2/4 sur un seul exercice) elle est seulement signalée.
# N6 garde la règle du 20/12 matin : toute notion faible bloque.
MINIMUM_QUESTIONS_BLOCAGE_N1_N5 = 8
# Lot « couverture » (validé par Amor le 21/12/2026 : 1a, 2a, 3a), chapitre 1,
# N1-N5 seulement. Le conseil « niveau suivant » demande en plus :
# - chaque notion du niveau vue sur au moins 8 questions (2 exercices) ;
#   notion = opération/compétence en N1-N2, sous-chapitre en N3-N5 ;
# - des exercices du niveau faits sur au moins 2 jours différents.
# Sinon le statut est « a_completer » et le conseil nomme ce qui reste.
CHAPITRE_COUVERTURE = "1. Opérations"
NIVEAU_MAX_COUVERTURE = 5
# Allègement validé par Amor le 22/12/2026 (risque d'ennui) : chaque notion
# vue sur au moins 1 exercice (4 questions), sans condition de jours. Une
# notion faible se rattrape au niveau suivant (mêmes notions de N1 à N5).
MINIMUM_QUESTIONS_COUVERTURE = 4
MINIMUM_JOURS_COUVERTURE = 1
# Exercices mélangés (validé par Amor le 23/12/2026) : en N1-N2, 2 questions
# par opération suffisent (5 exercices en N1, 6 en N2) ; une opération à
# 0/2 bloque, à 1/2 elle est signalée et bloque si elle se confirme sur 4
# questions. N3-N5 gardent 4 questions par partie (5 exercices).
MINIMUM_QUESTIONS_COUVERTURE_N1_N2 = 2
MINIMUM_QUESTIONS_NOTION_N1_N2 = 2
MINIMUM_QUESTIONS_BLOCAGE_N1_N2 = 4


def minimum_couverture(niveau):
    return MINIMUM_QUESTIONS_COUVERTURE_N1_N2 if niveau in (1, 2) else MINIMUM_QUESTIONS_COUVERTURE
PARTIES_CHAPITRE_1 = (
    "Addition, soustraction et multiplication de nombres décimaux",
    "Division euclidienne, multiples et diviseurs",
    "Division par un nombre décimal",
    "Priorités opératoires",
    "Distributivité simple",
)


def notions_attendues(chapitre, niveau):
    """Liste ordonnée des notions à couvrir, ou None si la règle ne s'applique pas."""
    if chapitre != CHAPITRE_COUVERTURE or not 1 <= niveau <= NIVEAU_MAX_COUVERTURE:
        return None
    if niveau in (1, 2):
        try:
            if niveau == 1:
                from banque_n1_competences import COMPETENCES_N1 as repertoire
            else:
                from banque_n2_competences import COMPETENCES_N2 as repertoire
        except ImportError:
            return None
        return [f["libelle"] for f in repertoire.values()
                if isinstance(f, dict) and f.get("libelle")]
    return list(PARTIES_CHAPITRE_1)


SEUIL_DEFI = 0.8


def dernier_defi(lignes):
    """Dernier Défi de passage évalué : {"bonnes", "total", "reussi", "ratees", "date"}."""
    defis = [p for p in lignes if p.get("defi") and p.get("questions_pedagogiques")]
    if not defis:
        return None
    p = max(defis, key=lambda x: x.get("date") or "")
    qs = p["questions_pedagogiques"]
    bonnes = sum(bool(q["bonne"]) for q in qs)
    ratees = []
    for q in qs:
        if not q["bonne"]:
            nom = (q.get("competences") or [None])[0] if p["niveau"] <= 2 else q.get("notion")
            if nom and nom not in ratees:
                ratees.append(nom)
    return {"bonnes": bonnes, "total": len(qs), "date": p.get("date"),
            "reussi": bool(qs) and bonnes >= SEUIL_DEFI * len(qs), "ratees": ratees}


def _jour_local(date):
    """Jour calendaire à l'heure française (les dates Supabase sont en UTC)."""
    if not isinstance(date, str) or len(date) < 10:
        return None
    try:
        from datetime import datetime
        from zoneinfo import ZoneInfo
        moment = datetime.fromisoformat(date.replace("Z", "+00:00"))
        if moment.tzinfo is not None:
            moment = moment.astimezone(ZoneInfo("Europe/Paris"))
        return moment.date().isoformat()
    except (ValueError, KeyError, ImportError):
        return date[:10]


def couverture_niveau(chapitre, niveau, stats, lignes):
    """{"manquantes": [(notion, questions vues)], "jours": n} ou None."""
    attendues = notions_attendues(chapitre, niveau)
    if not attendues:
        return None
    vues = stats["competences"] if niveau in (1, 2) else stats["notions"]
    manquantes = [(nom, (vues.get(nom) or {}).get("total", 0)) for nom in attendues]
    manquantes = [(nom, total) for nom, total in manquantes
                  if total < minimum_couverture(niveau)]
    manquantes.sort(key=lambda m: m[1])  # Les moins travaillées d'abord.
    jours = {_jour_local(p.get("date")) for p in lignes} - {None}
    return {"manquantes": manquantes, "jours": len(jours)}


def _est_bloquante(difficulte, niveau):
    if niveau >= 6:
        return True
    confirme = (MINIMUM_QUESTIONS_BLOCAGE_N1_N2 if niveau in (1, 2)
                else MINIMUM_QUESTIONS_BLOCAGE_N1_N5)
    return (difficulte["total"] >= confirme
            or 4 * difficulte["erreurs"] >= 3 * difficulte["total"])


def _libelle_operation(code):
    """Libellé d'une compétence N1-N2 (« N1-DVS » → « Diviseurs »), sinon None."""
    if not isinstance(code, str) or not code.startswith(("N1-", "N2-")):
        return None
    try:
        if code.startswith("N1-"):
            from banque_n1_competences import COMPETENCES_N1 as repertoire
        else:
            from banque_n2_competences import COMPETENCES_N2 as repertoire
    except ImportError:
        return None
    fiche = repertoire.get(code)
    libelle = fiche.get("libelle") if isinstance(fiche, dict) else None
    return libelle if isinstance(libelle, str) and libelle.strip() else None


def questions_pedagogiques(exercice, resultats_champs):
    """Retourne (questions, presence_libre, fiable_numero).

    Ne déduit jamais une compétence de l'intitulé ou de l'ordre des réponses.
    Les anciens exercices sans champ `question` restent affichables, mais
    ne participent pas aux recommandations sur les étapes d'un problème.
    """
    if not isinstance(exercice, dict) or not isinstance(resultats_champs, list):
        return [], False, False
    if exercice.get("reponse_attendue") is not None:
        if len(resultats_champs) != 1:
            return [], False, False
        return [{"numero": 1, "bonne": bool(resultats_champs[0]),
                 "competences": [], "explicite": False}], False, False

    champs = [c for c in exercice.get("champs_reponse", []) if isinstance(c, dict)]
    evaluables = [c for c in champs if c.get("type") != "texte_libre"]
    if len(evaluables) != len(resultats_champs):
        # Résultats donnés par question (cases jumelles de la division
        # euclidienne) : chaque case reçoit le résultat de sa question.
        groupes = groupes_questions(evaluables)
        if len(groupes) != len(resultats_champs):
            return [], False, False
        resultats_champs = [r for g, r in zip(groupes, resultats_champs) for _ in g]
    numero_fiable = bool(evaluables) and all(
        type(c.get("question")) is int and 1 <= c["question"] <= 50
        for c in evaluables
    )
    # Ne pas présenter l'avant-dernière question comme la résolution finale
    # lorsqu'une dernière question entièrement rédigée n'est pas évaluée.
    champs_libres = [c for c in champs if c.get("type") == "texte_libre"]
    if numero_fiable and champs_libres:
        if (any(type(c.get("question")) is not int for c in champs_libres)
                or max(c["question"] for c in champs_libres)
                > max(c["question"] for c in evaluables)):
            numero_fiable = False
    # Le mélange de numéros renseignés et absents ne doit pas fusionner
    # arbitrairement des champs dans une même question.
    groupes = {}
    for i, (champ, statut) in enumerate(zip(evaluables, resultats_champs), 1):
        numero = champ["question"] if numero_fiable else i
        g = groupes.setdefault(numero, {"numero": numero,
                                       "bonnes_champs": [], "competences": set(),
                                       "explicite": numero_fiable})
        g["bonnes_champs"].append(bool(statut))
        # Défi de passage (22/12/2026) : chaque question porte sa partie.
        partie = champ.get("mathicap_partie")
        if isinstance(partie, str) and partie.strip():
            g["notion"] = partie.strip()[:100]
        competence = champ.get("mathicap_competence")
        if isinstance(competence, str) and competence.strip():
            g["competences"].add(competence.strip()[:100])
        else:
            # N1-N2 : chaque case porte le code de son opération (« N1-ADD »).
            operation = _libelle_operation(champ.get("competence"))
            if operation:
                g["competences"].add(operation)
    # Les métadonnées pédagogiques explicites sont prioritaires.
    # Le répertoire contrôlé prend le relais pour les modèles du chapitre
    # Opérations (schémas historiques et banque du 1/12/2026) ; pas de
    # déduction depuis une position seule.
    etiquettes = competences_par_question(exercice) if numero_fiable else {}
    questions = [
        {"numero": numero, "bonne": all(g["bonnes_champs"]),
         "competences": (sorted(g["competences"])
                         if g["competences"] else etiquettes.get(numero, [])),
         "explicite": numero_fiable,
         **({"notion": g["notion"]} if g.get("notion") else {})}
        for numero, g in sorted(groupes.items())
    ]
    libre = any(c.get("type") == "texte_libre" for c in champs)
    return questions, libre, numero_fiable


def _etape(question, questions, niveau):
    """Niveaux 7-9 uniquement : positions dans un problème, pas compétences."""
    if niveau < 7 or len(questions) < 2 or not all(q["explicite"] for q in questions):
        return None
    if question["numero"] == questions[0]["numero"]:
        return "Début du problème"
    if question["numero"] == questions[-1]["numero"]:
        return "Résolution finale"
    return "Étapes intermédiaires"


def resumer_questions(points):
    """Agrège les premiers résultats notables et l'état ACTUEL des rédactions.

    L'achèvement de la saisie n'est pas une preuve de réussite autonome :
    seules les parties automatiquement vérifiables entrent dans le score.
    """
    q_total = q_bonnes = total_champs = bonnes_champs = 0
    entierement_saisis = 0
    sans_redaction = 0
    redactions_renseignees = 0
    redactions_manquantes = 0
    libres = 0
    sans_numerotation = 0
    positions = defaultdict(lambda: {"total": 0, "bonnes": 0})
    etapes = defaultdict(lambda: {"total": 0, "bonnes": 0})
    competences = defaultdict(lambda: {"total": 0, "bonnes": 0})
    notions = defaultdict(lambda: {"total": 0, "bonnes": 0})

    for p in points:
        qs = p.get("questions_pedagogiques", [])
        if not qs:
            continue
        total_champs += p["total"]
        bonnes_champs += p["bonnes"]
        q_total += len(qs)
        q_bonnes += sum(q["bonne"] for q in qs)
        if p.get("avec_texte_libre"):
            libres += 1
            if p.get("redaction_actuellement_renseignee") is True:
                redactions_renseignees += 1
                entierement_saisis += 1
            else:
                # Inconnu/non sauvegardé : on ne présume pas la saisie complète.
                redactions_manquantes += 1
        else:
            sans_redaction += 1
            entierement_saisis += 1
        if not p.get("numero_question_fiable"):
            sans_numerotation += 1
        niveau = p["niveau"]
        for q in qs:
            if q["explicite"]:
                position = positions[q["numero"]]
                position["total"] += 1
                position["bonnes"] += int(q["bonne"])
            etape = _etape(q, qs, niveau)
            if etape:
                g = etapes[etape]
                g["total"] += 1
                g["bonnes"] += int(q["bonne"])
            for tag in q["competences"]:
                g = competences[tag]
                g["total"] += 1
                g["bonnes"] += int(q["bonne"])
        partie = p.get("notion")
        for q in qs:
            # Une question peut porter sa propre partie (Défi de passage).
            nom = q.get("notion") or partie
            if isinstance(nom, str) and nom.strip():
                g = notions[nom.strip()]
                g["total"] += 1
                g["bonnes"] += int(q["bonne"])

    return {"questions": q_total, "questions_bonnes": q_bonnes,
            "champs": total_champs, "champs_bons": bonnes_champs,
            # Au premier clic valide, tous les champs NOTABLES étaient remplis.
            # Les rédactions proviennent de la sauvegarde ACTUELLE ; elles peuvent
            # avoir été écrites ou modifiées après la première vérification.
            "problemes_entierement_renseignes": entierement_saisis,
            "problemes_sans_redaction": sans_redaction,
            "problemes_redaction_renseignee": redactions_renseignees,
            "problemes_redaction_manquante": redactions_manquantes,
            # Ancienne clé conservée pour compatibilité interne, à ne pas
            # présenter comme « nombre total de problèmes terminés ».
            "problemes_termines_evaluables": sans_redaction,
            "problemes_avec_texte_libre": libres,
            "sans_numerotation": sans_numerotation,
            "positions": dict(positions), "etapes": dict(etapes),
            "competences": dict(competences), "notions": dict(notions)}


def _difficultes_significatives(agregat, minimum=5, nature="etape",
                                erreurs_minimum=3):
    """Repère des difficultés répétées, jamais une erreur isolée.

    N7-N9 : au moins 5 questions et 3 erreurs. N1-N6 (20/12/2026) : au
    moins 4 questions (un exercice) et au moins 50 % d'erreurs.
    """
    return sorted(
        [{"label": label, "total": g["total"],
          "erreurs": g["total"] - g["bonnes"], "nature": nature}
         for label, g in agregat.items()
         if g["total"] >= minimum
         and g["total"] - g["bonnes"] >= erreurs_minimum
         and 2 * (g["total"] - g["bonnes"]) >= g["total"]],
        key=lambda x: (x["erreurs"] / x["total"], x["erreurs"]), reverse=True,
    )


def _cible_entrainement(points, difficultes):
    """Exercice d'origine réellement raté sur une étape ciblée.

    Les possibilités de génération seront revalidées dans app.py (et côté
    serveur sur la série appartenant à l'élève) AVANT création de la série.
    """
    if not difficultes:
        return None
    difficulte = difficultes[0]
    label = difficulte["label"]
    nature = difficulte.get("nature")
    # Choisir un exercice portant réellement sur la même famille de tâches,
    # pas simplement un exercice où la dernière réponse est incorrecte.
    for p in points:
        if p.get("defi"):
            continue  # Le Défi n'a pas de « même modèle » à refaire.
        qs = p.get("questions_pedagogiques", [])
        if nature == "famille":
            erreurs = [q for q in qs if not q["bonne"] and label in q["competences"]]
        elif nature == "etape":
            erreurs = [q for q in qs if not q["bonne"]
                       and _etape(q, qs, p["niveau"]) == label]
        else:
            erreurs = [q for q in qs if not q["bonne"] and (
                label in q["competences"]
                or label == f"Notion : {q.get('notion') or p.get('notion', '')}"
            )]
        if erreurs:
            return {"code_reprise": p.get("code_reprise"),
                    "numero_exercice": p.get("numero"),
                    "serie_id": p.get("serie_id"),
                    "chapitre": p["chapitre"], "niveau": p["niveau"],
                    "etape": label, "exercice_id": p.get("exercice_id")}
    return None


def analyser_bilan(points):
    """Retourne une synthèse par chapitre ET niveau, jamais de mélange des niveaux.

    Les statistiques portent sur les premières vérifications valides déjà
    filtrées par l'appelant. La tendance récente est évaluée sur 12 problèmes.
    """
    groupes = defaultdict(list)
    for point in points:
        if (isinstance(point, dict) and isinstance(point.get("chapitre"), str)
                and point["chapitre"] and type(point.get("niveau")) is int):
            groupes[(point["chapitre"], point["niveau"])].append(point)

    sorties = []
    for (chapitre, niveau), lignes in sorted(groupes.items(), key=lambda item: (item[0][0], item[0][1])):
        # Trier même si des données arrivent hors ordre.
        lignes = sorted(lignes, key=lambda p: p.get("date") or "", reverse=True)
        stats = resumer_questions(lignes)
        recents = resumer_questions(lignes[:12])
        # Une famille de tâches et une étape sont deux lectures distinctes :
        # conserver les DEUX permet de repérer une dernière question souvent
        # ratée, même lorsqu'elle couvre des familles mathématiques variées.
        familles = _difficultes_significatives(
            recents["competences"], nature="famille")
        if niveau >= 7:
            etapes = _difficultes_significatives(
                recents["etapes"], nature="etape")
            difficultes = familles + etapes
        else:
            # N1-N6 : tout l'historique du niveau (C1 b), seuils du 20/12.
            # En N1-N2, l'opération (plus précise) remplace la notion.
            reglage = {"minimum": (MINIMUM_QUESTIONS_NOTION_N1_N2 if niveau in (1, 2)
                                   else MINIMUM_QUESTIONS_NOTION_N1_N6),
                       "erreurs_minimum": 1}
            familles = _difficultes_significatives(
                stats["competences"], nature="famille", **reglage)
            if stats["competences"]:
                difficultes = familles
            else:
                notions = {f"Notion : {nom}": v
                           for nom, v in stats["notions"].items()}
                difficultes = familles + _difficultes_significatives(
                    notions, nature="notion", **reglage)
        apres = [p for p in lignes if p.get("entrainement_cible")]
        avant = [p for p in lignes if not p.get("entrainement_cible")]
        avant_stats = resumer_questions(avant)
        apres_stats = resumer_questions(apres)
        taux = (stats["questions_bonnes"] / stats["questions"]
                if stats["questions"] else None)
        eligible = None
        if niveau >= 7:
            if stats["problemes_entierement_renseignes"] < 6 or stats["questions"] < 20:
                eligible = "echantillon_insuffisant"
            elif taux is None or taux < .8 or difficultes:
                eligible = "a_consolider"
            elif recents["sans_numerotation"] > 0:
                eligible = "analyse_incomplete"
            elif stats["problemes_avec_texte_libre"]:
                # Les résultats numériques seuls ne certifient pas une
                # rédaction, mais ne doivent pas non plus effacer les progrès.
                eligible = "progression_sous_reserve_redaction"
            else:
                eligible = "progression_envisageable"
        else:
            for d in difficultes:
                d["bloquante"] = _est_bloquante(d, niveau)
            if stats["questions"] < MINIMUM_QUESTIONS_N1_N6:
                eligible = "echantillon_insuffisant"
            elif (taux is not None and taux >= .8
                    and not any(d["bloquante"] for d in difficultes)):
                eligible = "encourageant"
            else:
                eligible = "a_consolider"
        couverture = (couverture_niveau(chapitre, niveau, stats, lignes)
                      if niveau <= NIVEAU_MAX_COUVERTURE else None)
        if eligible == "encourageant" and couverture and (
                couverture["manquantes"]
                or couverture["jours"] < MINIMUM_JOURS_COUVERTURE):
            eligible = "a_completer"
        # Défi de passage (22/12/2026) : le dernier Défi du niveau, s'il est
        # réussi, suffit pour conseiller le niveau suivant.
        defi = dernier_defi(lignes) if niveau <= NIVEAU_MAX_COUVERTURE else None
        if defi and defi["reussi"]:
            eligible = "defi_reussi"
        sorties.append({
            "couverture": couverture, "defi": defi,
            "chapitre": chapitre, "niveau": niveau,
            "points": lignes, "stats": stats, "recents": recents,
            "difficultes": difficultes,
            "cible": _cible_entrainement(lignes, difficultes),
            "statut": eligible, "taux": taux,
            "avant": avant_stats, "apres": apres_stats,
        })
    return sorties


def _fragilite_resolution_finale(g):
    """Conseil de vigilance, distinct d'une difficulté répétée bloquante.

    Un écart modéré sur la synthèse ne doit pas être ignoré quand la moyenne
    dépasse 80 %, ni transformer des réponses rédigées en erreurs.
    """
    if g.get("niveau", 0) < 7:
        return None
    etapes = g.get("stats", {}).get("etapes", {})
    finale = etapes.get("Résolution finale") or {}
    total = finale.get("total", 0)
    bonnes = finale.get("bonnes", 0)
    # Échantillon minimal : éviter un message pour 1 ou 2 réponses.
    if total < 6 or not 0 <= bonnes <= total:
        return None
    if bonnes / total >= 0.75:
        return None
    # Cette information est un signal d'attention, pas un diagnostic causal.
    return (f"Sur les questions de résolution finale automatiquement évaluables, "
            f"tu as réussi {bonnes} réponses sur {total} "
            f"({round(100 * bonnes / total)} %). "
            "Cette étape mérite encore un entraînement, sans que cela "
            "constitue à lui seul un blocage de progression.")


def _nom_difficulte(d):
    label = d["label"]
    return label[len("Notion : "):] if label.startswith("Notion : ") else label


def _proposition_a_completer(g, n, taux, a_surveiller):
    """Taux atteint, mais niveau pas encore assez couvert (lot du 21/12/2026)."""
    c = g.get("couverture") or {"manquantes": [], "jours": 0}
    phrases = [f"Tu as réussi {taux} % des questions, bravo."]
    manquantes = c["manquantes"]
    if manquantes:
        nature = "opération" if n in (1, 2) else "partie"
        visibles = manquantes[:4]
        liste = ", ".join(
            f"« {nom} » (pas encore travaillée)" if not total else
            f"« {nom} » ({total} question{'s' if total > 1 else ''} sur "
            f"{minimum_couverture(n)})" for nom, total in visibles)
        reste = len(manquantes) - len(visibles)
        if reste:
            liste += f" et {reste} autre{'s' if reste > 1 else ''} {nature}{'s' if reste > 1 else ''}"
        phrases.append(
            f"Avant de passer au niveau {n + 1}, travaille encore : {liste}. "
            f"Chaque {nature} du niveau doit être travaillée sur au moins "
            f"{minimum_couverture(n)} questions.")
    if c["jours"] < MINIMUM_JOURS_COUVERTURE and manquantes:
        phrases.append(
            "Fais-en une partie un autre jour : le niveau suivant demande "
            f"des exercices faits sur au moins {MINIMUM_JOURS_COUVERTURE} "
            "jours différents.")
    elif c["jours"] < MINIMUM_JOURS_COUVERTURE:
        phrases.append(
            f"Reviens un autre jour faire une série du niveau {n} : si tu "
            "réussis encore, tu pourras passer au niveau suivant.")
    if a_surveiller:
        phrases.append("À surveiller : " + ", ".join(
            f"« {_nom_difficulte(d)} » ({_reussies_sur(d)})" for d in a_surveiller) + ".")
    return " ".join(phrases)


def _reussies_sur(d):
    """« 1 réussie sur 2 », « 3 réussies sur 4 » (audit du 24/12/2026)."""
    bonnes = d["total"] - d["erreurs"]
    return f"{bonnes} réussie{'s' if bonnes > 1 else ''} sur {d['total']}"


def _conseil_n1_n6(g):
    """N1-N6 (lot du 20/12/2026) : textes sans contradiction, notions nommées."""
    s = g["stats"]
    n = g["niveau"]
    nb = s["questions"]
    bonnes = s["questions_bonnes"]
    taux = round(100 * bonnes / nb) if nb else 0
    constat = (f"Niveau {n} : {bonnes}/{nb} questions "
               f"automatiquement évaluables réussies ({taux} %) "
               f"sur {len(g['points'])} exercice(s) suivi(s).")
    faibles = [d for d in g["difficultes"] if d.get("bloquante", True)][:3]
    a_surveiller = [d for d in g["difficultes"] if not d.get("bloquante", True)][:3]
    if g["difficultes"]:
        details = " ; ".join(
            f"« {_nom_difficulte(d)} » : {d['erreurs']} "
            f"erreur{'s' if d['erreurs'] > 1 else ''} sur {d['total']} questions"
            for d in (faibles + a_surveiller)[:3])
        interpretation = (
            f"Sur l'ensemble de tes exercices du niveau {n}, les erreurs "
            f"portent surtout sur : {details}. Ce constat ne suffit pas à "
            "identifier la cause des erreurs.")
    else:
        interpretation = (
            "Aucune notion faible n'a été repérée : au moins la moitié des "
            "questions de chaque notion sont réussies.")
    statut = g["statut"]
    if statut == "echantillon_insuffisant":
        proposition = (
            f"Continue à t'entraîner au niveau {n} : {nb}/"
            f"{MINIMUM_QUESTIONS_N1_N6} questions évaluées sans correction. "
            f"Il en faut au moins {MINIMUM_QUESTIONS_N1_N6} pour un conseil fiable.")
    elif statut == "encourageant" and a_surveiller:
        noms = ", ".join(
            f"« {_nom_difficulte(d)} » ({_reussies_sur(d)})" for d in a_surveiller)
        proposition = (
            f"Tu as réussi {taux} % des questions. Tu peux envisager le "
            f"niveau {n + 1}. À surveiller : {noms}.")
    elif statut == "encourageant":
        proposition = (
            f"Tu as réussi {taux} % des questions, sans notion faible. "
            f"Tu peux envisager le niveau {n + 1}, tout en continuant à "
            "consolider tes acquis.")
    elif statut == "defi_reussi":
        d = g["defi"]
        proposition = (f"Défi niveau {n} réussi : {d['bonnes']}/{d['total']}. "
                       f"Tu peux passer au niveau {n + 1}.")
        # Audit du 23/12 : les notions faibles des exercices (même après le
        # Défi) sont aussi nommées, sans retirer le droit de passer.
        noms = list(d["ratees"])
        for diff in faibles + a_surveiller:
            nom = _nom_difficulte(diff)
            if nom not in noms:
                noms.append(nom)
        if noms:
            proposition += " À surveiller : " + ", ".join(
                f"« {nom} »" for nom in noms) + "."
    elif statut == "a_completer":
        proposition = _proposition_a_completer(g, n, taux, a_surveiller)
    elif faibles:
        noms = ", ".join(f"« {_nom_difficulte(d)} »" for d in faibles)
        proposition = f"Reste au niveau {n} pour le moment. Retravaille d'abord {noms}."
        if taux >= 80:
            proposition += (
                f" Ton taux de réussite ({taux} %) est bon, mais "
                + ("cette notion doit" if len(faibles) == 1 else "ces notions doivent")
                + " d'abord être mieux réussie" + ("" if len(faibles) == 1 else "s")
                + " avant le niveau suivant.")
    else:
        proposition = (
            f"Ton taux de réussite est de {taux} %. Il faut 80 % pour "
            f"envisager le niveau suivant. Continue au niveau {n} : refais "
            "des séries pour consolider.")
        if a_surveiller:
            proposition += " Travaille en priorité " + ", ".join(
                f"« {_nom_difficulte(d)} »" for d in a_surveiller) + "."
    if statut != "defi_reussi" and g.get("defi") and not g["defi"]["reussi"]:
        d = g["defi"]
        proposition += (f" Dernier Défi niveau {n} : {d['bonnes']}/{d['total']}."
                        + (" Entraîne-toi sur " + ", ".join(f"« {nom} »" for nom in d["ratees"])
                           + ", puis réussis un nouveau Défi pour valider le niveau."
                           if d["ratees"] else ""))
    return constat, interpretation, proposition


def conseil_argumente(g):
    """Conseil actionnable : réussite, fragilités, réserve et prochaine étape."""
    s = g["stats"]
    n = g["niveau"]
    if n <= 6:
        return _conseil_n1_n6(g)
    nb = s["questions"]
    taux = round(100 * s["questions_bonnes"] / nb) if nb else 0
    constat = (f"Niveau {n} : {s['questions_bonnes']}/{nb} questions "
               f"automatiquement évaluables réussies ({taux} %) "
               f"sur {len(g['points'])} exercice(s) suivi(s).")
    fragilite = _fragilite_resolution_finale(g)
    if g["difficultes"]:
        d = g["difficultes"][0]
        sujet = ("les tâches de type" if d.get("nature") == "famille"
                 else "l'étape" if d.get("nature") == "etape"
                 else "la notion")
        interpretation = (
            f"Sur les 12 derniers exercices au maximum, les erreurs se répètent "
            f"sur {sujet} « {d['label']} » : "
            f"{d['erreurs']} erreurs sur {d['total']} questions évaluées. "
            "Ce constat ne suffit pas à identifier la cause des erreurs."
        )
    elif fragilite:
        interpretation = fragilite
    elif n >= 7 and g["recents"]["sans_numerotation"]:
        interpretation = (
            "Certaines questions ne possèdent pas de numéro pédagogique fiable ; "
            "l'analyse des étapes peut être incomplète."
        )
    else:
        interpretation = (
            "Aucune difficulté répétée importante n'a été détectée "
            "sur les réponses automatiquement évaluables."
        )
    statut = g["statut"]
    if statut == "echantillon_insuffisant":
        if n >= 7:
            proposition = (
                f"Continue au niveau {n} : "
                f"{s['problemes_entierement_renseignes']}/6 problèmes "
                f"entièrement renseignés et {s['questions']}/20 questions "
                "automatiquement évaluables. Il faut davantage de résultats "
                "pour donner un conseil de passage fiable."
            )
        else:
            proposition = (
                "Continue à t'entraîner au même niveau : il faut davantage "
                "de réponses pour établir une tendance."
            )
    elif statut == "progression_sous_reserve_redaction":
        ouverture = (f"Tu peux envisager le niveau {n + 1} "
                     if n < 9 else "Tu as atteint les critères du niveau 9")
        proposition = (
            ouverture + ": les critères quantitatifs "
            "et le taux de réussite sur les questions automatiquement notées "
            "sont atteints, sans difficulté répétée importante détectée. "
        )
        if fragilite:
            proposition += (
                f"Avant de commencer, consolide la résolution finale avec "
                f"quelques problèmes complets du niveau {n}. "
            )
        proposition += (
            "Les réponses rédigées ne sont pas notées automatiquement : "
            "leur vérification reste nécessaire pour confirmer la maîtrise "
            "complète du niveau."
        )
    elif statut == "progression_envisageable":
        ouverture = (f"Tu peux envisager le niveau {n + 1}" if n < 9
                     else "Tu as atteint les critères du niveau 9")
        proposition = ouverture + " : les critères prévus sont atteints."
        if fragilite:
            proposition += (
                f" Pour renforcer tes acquis, travaille encore quelques "
                f"résolutions finales sur des problèmes du niveau {n}."
            )
    elif statut in ("a_consolider", "analyse_incomplete"):
        proposition = (
            f"Poursuis pour le moment au niveau {n}. "
            "Refais des problèmes complets en ciblant les difficultés observées, "
            "puis compare tes nouvelles réponses."
        )
    else:
        proposition = (
            "Tes résultats sont encourageants. Tu peux envisager le niveau "
            "suivant, tout en continuant à consolider tes acquis."
        )
    return constat, interpretation, proposition
