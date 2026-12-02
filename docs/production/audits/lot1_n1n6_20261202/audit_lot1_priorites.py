"""Audit du lot 1 (référentiel N1-N9) : partie Priorités, N1 à N6.

Usage, depuis la racine du dépôt :
    python docs/production/audits/lot1_n1n6_20261202/audit_lot1_priorites.py

1 000 tirages par gabarit (graines 0 à 999). Écrit RESULTATS.md à côté du script.
"""
import pathlib
import random
import re
import sys

RACINE = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(RACINE))
import banque_n1_n6 as b  # noqa: E402

TIRAGES = 1000
SORTIE = pathlib.Path(__file__).with_name("RESULTATS.md")


def evaluer(expression):
    texte = (expression.replace("×", "*").replace("÷", "/").replace("−", "-")
             .replace("[", "(").replace("]", ")").replace(" ", "").replace(" ", ""))
    texte = re.sub(r"(\d),(\d)", r"\1.\2", texte)
    assert re.fullmatch(r"[\d.+\-*/()]+", texte), expression
    return eval(texte, {"__builtins__": {}})


def defauts_texte(texte):
    motifs = {
        "point décimal": r"\d\.\d", "tiret": r" - ", "négatif": r"=\s*−",
        "plus de 2 décimales": r",\d{3,}", "milliers sans espace": r"(?<![\d,])\d{4,}",
    }
    return [nom for nom, m in motifs.items() if re.search(m, texte)]


lignes = ["# Audit lot 1 — Priorités opératoires, N1 à N6 (2 décembre 2026)", "",
          f"{TIRAGES} tirages par gabarit, graines 0 à {TIRAGES - 1}. "
          "Oracle : chaque réponse est recalculée à partir du texte affiché.", "",
          "| Gabarit | Tirages | Énoncés différents | Réponse min | Réponse max | Erreurs d'oracle | Défauts d'écriture |",
          "| --- | --- | --- | --- | --- | --- | --- |"]
total_erreurs = 0
for niveau, gabarits in b.GABARITS_CALCUL_PRIORITES.items():
    for ident, gabarit in gabarits.items():
        exprs, valeurs, erreurs, defauts = set(), [], 0, 0
        for i in range(TIRAGES):
            random.seed(i)
            expr, valeur, correction = gabarit(i % 4)
            exprs.add(expr)
            valeurs.append(valeur)
            if valeur <= 0 or any(abs(evaluer(e) - valeur) > 1e-6 for e in correction.split(" = ")):
                erreurs += 1
            defauts += bool(defauts_texte(expr + "\n" + correction))
        total_erreurs += erreurs + defauts
        lignes.append(f"| {ident} | {TIRAGES} | {len(exprs)} | {min(valeurs)} | {max(valeurs)} | {erreurs} | {defauts} |")

for ident, gabarit in b.GABARITS_PROBLEMES_PRIORITES.items():
    enonces, valeurs, erreurs, defauts = set(), [], 0, 0
    for i in range(TIRAGES):
        random.seed(i)
        enonce, correction, champs = gabarit()
        enonces.add(enonce)
        for bloc, champ in zip(correction.split("\n\n"), champs):
            calcul = bloc.split("\n")[0].split(" : ", 1)[1].rstrip(".").replace(" €", "")
            expr, res = calcul.rsplit(" = ", 1)
            valeurs.append(champ["attendu"])
            if champ["attendu"] < 0 or abs(evaluer(expr) - champ["attendu"]) > 1e-6:
                erreurs += 1
        defauts += bool(defauts_texte(enonce + "\n" + correction))
    total_erreurs += erreurs + defauts
    lignes.append(f"| {ident} | {TIRAGES} | {len(enonces)} | {min(valeurs)} | {max(valeurs)} | {erreurs} | {defauts} |")

lignes += ["", f"**Total des anomalies : {total_erreurs}.**", "", "## Un exemple par niveau (graine 1)", ""]
for niveau in range(1, 7):
    random.seed(1)
    ex = b.generer_priorites(niveau)
    lignes += [f"### N{niveau} — {ex['id']}", "", "```", ex["enonce"], "", "Correction :", ex["correction"], "```", ""]
SORTIE.write_text("\n".join(lignes), encoding="utf-8")
print(f"Anomalies : {total_erreurs}. Résultats : {SORTIE}")
sys.exit(1 if total_erreurs else 0)
