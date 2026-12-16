"""Audit du lot 4 (référentiel N1-N9) : relance de l’audit du lot 3 avec les
nouveaux problèmes N6 (EUC-P4, EUC-P5, DIS-P4, DIS-P5), N1 à N6.

Usage, depuis la racine du dépôt :
    python docs/production/audits/lot4_n6_20261203/audit_lot4.py

1 000 tirages par gabarit (graines 0 à 999). Écrit RESULTATS.md à côté du script.
L'oracle est celui des tests du lot 3 : chaque réponse est recalculée à partir
du seul texte affiché à l'élève.
"""
import pathlib
import random
import re
import sys

RACINE = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(RACINE))
import banque_n1_n6 as b  # noqa: E402
import mathicap_saisie as ms  # noqa: E402
from test_lot1_n1_n6_priorites_20261202 import evaluer  # noqa: E402
from test_lot3_euclidienne_distributivite_20261203 import (  # noqa: E402
    oracle_euclidienne, oracle_probleme)
from test_enrichissement_n1n6_20261205 import oracle_euc  # noqa: E402  (nouveaux modèles)

TIRAGES = 1000
SORTIE = pathlib.Path(__file__).with_name("RESULTATS.md")


def defauts_texte(texte):
    motifs = {
        "point décimal": r"\d\.\d", "tiret": r" - ", "négatif": r"=\s*−",
        "plus de 2 décimales": r",\d{3,}", "milliers sans espace": r"(?<![\d,])\d{4,}",
        "montant à 1 décimale": r"(?<![\d,])\d+,\d €", "montant ,00": r",00 €",
    }
    return [nom for nom, m in motifs.items() if re.search(m, texte)]


def juste(partie, expr, valeur):
    if partie == "EUC":
        texte = expr.split(". ")[-1] if expr.startswith("On donne") else expr
        try:
            return oracle_euclidienne(texte) == valeur
        except AssertionError:  # modèle de l'enrichissement du 5/12/2026
            return oracle_euc(texte) == valeur
    if expr.startswith("Sachant que "):
        expr = expr.split(", alors ", 1)[1]
    if "…" in expr:
        gauche, droite = expr.split(" = ")
        return abs(evaluer(gauche) - evaluer(droite.replace("…", str(valeur).replace(".", ",")))) < 1e-6
    return abs(evaluer(expr.split(", sachant que ")[0]) - valeur) < 1e-6


PARTIES = [
    ("EUC", "Division euclidienne, multiples et diviseurs", b.GABARITS_CALCUL_EUCLIDIENNE,
     b.GABARITS_PROBLEMES_EUCLIDIENNE, b.generer_division_euclidienne),
    ("DIS", "Distributivité simple", b.GABARITS_CALCUL_DISTRIBUTIVITE,
     b.GABARITS_PROBLEMES_DISTRIBUTIVITE, b.generer_distributivite),
]
lignes = ["# Audit lot 4 — Problèmes N6 (relance complète de l’audit du lot 3, 3 décembre 2026)", "",
          f"{TIRAGES} tirages par gabarit, graines 0 à {TIRAGES - 1}. "
          "Oracle : chaque réponse est recalculée à partir du texte affiché.", ""]
anomalies = 0
for code, nom, calculs, problemes, generer in PARTIES:
    lignes += [f"## {nom}", "",
               "| Gabarit | Énoncés différents | Réponse min | Réponse max | Erreurs d'oracle | Défauts d'écriture |",
               "| --- | --- | --- | --- | --- | --- |"]
    for niveau, gabarits in calculs.items():
        for ident, gabarit in gabarits.items():
            enonces, valeurs, erreurs, defauts = set(), [], 0, set()
            for i in range(TIRAGES):
                random.seed(i)
                expr, valeur, correction = gabarit(i % 4)
                enonces.add(expr)
                valeurs.append(valeur if not isinstance(valeur, tuple) else valeur[0])
                erreurs += not juste(code, expr, valeur)
                defauts.update(defauts_texte(expr + "\n" + correction))
            anomalies += erreurs + len(defauts)
            lignes.append(f"| {ident} | {len(enonces)} | {min(valeurs)} | {max(valeurs)} | "
                          f"{erreurs} | {', '.join(sorted(defauts)) or '0'} |")
    for ident, probleme in problemes.items():
        enonces, erreurs, defauts = set(), 0, set()
        for i in range(TIRAGES):
            random.seed(i)
            enonce, correction, champs = probleme()
            enonces.add(enonce)
            attendus = oracle_probleme(ident, enonce)
            erreurs += any(abs(c["attendu"] - a) > 1e-6 for c, a in zip(champs, attendus))
            defauts.update(defauts_texte(enonce + "\n" + correction))
        anomalies += erreurs + len(defauts)
        lignes.append(f"| {ident} | {len(enonces)} | — | — | {erreurs} | "
                      f"{', '.join(sorted(defauts)) or '0'} |")
    lignes += ["", "| Niveau | Exercices tirés | Questions par exercice | Exercices avec une division à cases jumelles |",
               "| --- | --- | --- | --- |"]
    for niveau in range(1, 7):
        questions, jumelles = set(), 0
        for i in range(TIRAGES):
            random.seed(i)
            ex = generer(niveau)
            questions.add(len(ms.groupes_questions(ex["champs_reponse"])))
            jumelles += any(c.get("jumelle") for c in ex["champs_reponse"])
        lignes.append(f"| N{niveau} | {TIRAGES} | {', '.join(map(str, sorted(questions)))} | {jumelles} |")
    lignes.append("")
lignes += [f"**Total des anomalies : {anomalies}.**", ""]
SORTIE.write_text("\n".join(lignes), encoding="utf-8")
print(f"Anomalies : {anomalies} — {SORTIE}")
