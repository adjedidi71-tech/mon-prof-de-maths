"""Audit du lot 2 (référentiel N1-N9) : Décimaux et Division par un décimal,
plus une passe de non-régression sur Priorités. N1 à N6.

Usage, depuis la racine du dépôt :
    python docs/production/audits/lot2_n1n6_20261202/audit_lot2.py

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
NOMBRE = r"\d+(?: \d{3})*(?:,\d+)?"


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
        "montant à 1 décimale": rf"(?<![\d,]),\d €|\d,\d €", "montant ,00": r",00 €",
    }
    return [nom for nom, m in motifs.items() if re.search(m, texte)]


def expression_juste(expr, valeur):
    if "…" in expr:
        gauche, droite = expr.split(" = ")
        return abs(evaluer(gauche) - evaluer(droite.replace("…", str(valeur)))) < 1e-6
    return abs(evaluer(expr) - valeur) < 1e-6


PARTIES = [
    ("Décimaux", b.GABARITS_CALCUL_DECIMAUX, b.GABARITS_PROBLEMES_DECIMAUX),
    ("Division par un décimal", b.GABARITS_CALCUL_DIVISION_DECIMAL,
     b.GABARITS_PROBLEMES_DIVISION_DECIMAL),
    ("Priorités (non-régression)", b.GABARITS_CALCUL_PRIORITES, b.GABARITS_PROBLEMES_PRIORITES),
]
lignes = ["# Audit lot 2 — Décimaux et Division par un décimal, N1 à N6 (2 décembre 2026)", "",
          f"{TIRAGES} tirages par gabarit, graines 0 à {TIRAGES - 1}. "
          "Oracle : chaque réponse est recalculée à partir du texte affiché.", ""]
total = 0
for nom, calculs, problemes in PARTIES:
    lignes += [f"## {nom}", "",
               "| Gabarit | Énoncés différents | Réponse min | Réponse max | Erreurs d'oracle | Défauts d'écriture |",
               "| --- | --- | --- | --- | --- | --- |"]
    for niveau, gabarits in calculs.items():
        for ident, gabarit in gabarits.items():
            exprs, valeurs, erreurs, defauts = set(), [], 0, 0
            for i in range(TIRAGES):
                random.seed(i)
                expr, valeur, correction = gabarit(i % 4)
                exprs.add(expr)
                valeurs.append(valeur)
                ok = valeur > 0 and expression_juste(expr, valeur)
                if ok and "…" not in expr:
                    ok = all(abs(evaluer(e) - valeur) < 1e-6 for e in correction.split(" = "))
                erreurs += not ok
                defauts += bool(defauts_texte(expr + "\n" + correction))
            total += erreurs + defauts
            lignes.append(f"| {ident} | {len(exprs)} | {min(valeurs)} | {max(valeurs)} | {erreurs} | {defauts} |")
    for ident, gabarit in problemes.items():
        enonces, valeurs, erreurs, defauts = set(), [], 0, 0
        for i in range(TIRAGES):
            random.seed(i)
            enonce, correction, champs = gabarit()
            enonces.add(enonce)
            for bloc, champ in zip(correction.split("\n\n"), champs):
                calcul = bloc.split("\n")[0].split(" : ", 1)[1].rstrip(".")
                expr, _ = calcul.rsplit(" = ", 1)
                valeurs.append(champ["attendu"])
                if champ["attendu"] <= 0 or abs(evaluer(expr) - champ["attendu"]) > 1e-6:
                    erreurs += 1
            defauts += bool(defauts_texte(enonce + "\n" + correction))
        total += erreurs + defauts
        lignes.append(f"| {ident} | {len(enonces)} | {min(valeurs)} | {max(valeurs)} | {erreurs} | {defauts} |")
    lignes.append("")

lignes += [f"**Total des anomalies : {total}.**", "", "## Un exemple par niveau (graine 2)", ""]
for nom, generer in (("Décimaux", b.generer_decimaux), ("Division par un décimal", b.generer_division_decimal)):
    for niveau in range(1, 7):
        random.seed(2)
        ex = generer(niveau)
        lignes += [f"### {nom} N{niveau} — {ex['id']}", "", "```", ex["enonce"], "",
                   "Correction :", ex["correction"], "```", ""]
SORTIE.write_text("\n".join(lignes), encoding="utf-8")
print(f"Anomalies : {total}. Résultats : {SORTIE}")
sys.exit(1 if total else 0)
