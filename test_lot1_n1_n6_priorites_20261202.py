"""Lot 1 du référentiel N1-N9 (2 décembre 2026) : partie pilote Priorités.

Vérifie le nouveau module `banque_n1_n6` et son raccordement dans app.py :
- 4 questions par exercice, une case par question ;
- chaque réponse attendue recalculée de façon indépendante à partir du texte ;
- aucune valeur négative, même intermédiaire ; virgule décimale ; signe « − » ;
- chaque gabarit testé 1 000 fois ;
- les autres parties restent sur leurs générateurs actuels.
"""
import ast
import pathlib
import random
import re
import unittest

import mathicap_chapitres
import banque_n1_n6 as b
from banque_n1_n6_enrichissement import NOUVEAUX_PROBLEMES

NOUVEAUX_PROBLEMES_PRI = set(NOUVEAUX_PROBLEMES["PRI"])
import mathicap_saisie as ms
from mathicap_format import nombre_fr

RACINE = pathlib.Path(__file__).resolve().parent
APP = (RACINE / "app.py").read_text(encoding="utf-8")
TIRAGES = 1000


def evaluer(expression):
    """Oracle indépendant : évalue le texte affiché à l'élève."""
    texte = (expression.replace("×", "*").replace("÷", "/").replace("−", "-")
             .replace("[", "(").replace("]", ")").replace(" ", "")
             .replace(" ", "").replace(" ", ""))
    texte = re.sub(r"(\d),(\d)", r"\1.\2", texte)
    if not re.fullmatch(r"[\d.+\-*/()]+", texte):
        raise ValueError(f"Expression inattendue : {expression!r}")
    return eval(texte, {"__builtins__": {}})  # noqa: S307 - texte contrôlé ci-dessus


def fonctions_app(*noms):
    arbre = ast.parse(APP)
    espace = {"_mc_banque_n1_n6": b, "_mc_chapitres": mathicap_chapitres, "random": random,
              "_mc_groupes_questions": ms.groupes_questions,
              "_mc_sac_tirage": lambda: {}}
    for noeud in arbre.body:
        if isinstance(noeud, ast.FunctionDef) and noeud.name in noms:
            exec(compile(ast.Module([noeud], []), "app.py", "exec"), espace)
    return espace


def verifier_texte(test, texte):
    test.assertNotRegex(texte, r"\d\.\d", "point décimal")
    test.assertNotIn(" - ", texte, "tiret au lieu du signe −")
    test.assertNotRegex(texte, r"−\s?\d+(?:,\d+)?\s*$", "résultat négatif en fin de ligne")
    test.assertNotRegex(texte, r"=\s*−", "valeur négative")
    test.assertNotRegex(texte, r",\d{3,}", "plus de 2 décimales")
    test.assertNotRegex(texte, r"(?<![\d,])\d{4,}", "milliers sans espace")


class TestGabaritsCalcul(unittest.TestCase):
    def test_chaque_gabarit_1000_tirages(self):
        for niveau, gabarits in b.GABARITS_CALCUL_PRIORITES.items():
            for ident, gabarit in gabarits.items():
                with self.subTest(gabarit=ident):
                    for i in range(TIRAGES):
                        random.seed(i)
                        expr, valeur, correction = gabarit(i % 4)
                        self.assertGreater(valeur, 0)
                        self.assertAlmostEqual(evaluer(expr), valeur, delta=1e-6)
                        etapes = correction.split(" = ")
                        self.assertEqual(etapes[0], expr)
                        for etape in etapes:
                            # Chaque étape vaut le résultat : correction cohérente.
                            self.assertAlmostEqual(evaluer(etape), valeur, delta=1e-6)
                            # Aucun nombre négatif écrit dans une étape.
                            self.assertNotRegex(etape, r"^−|\(−|\[−")
                        verifier_texte(self, expr + "\n" + correction)

    def test_aucune_soustraction_negative_de_gauche_a_droite(self):
        """Dans toute somme écrite (étape ou contenu d'une parenthèse),
        le total partiel calculé de gauche à droite reste positif."""
        nombre = r"\d+(?:,\d+)?"
        somme = re.compile(rf"^{nombre}(?: [+−] {nombre})+$")
        groupes = re.compile(r"[\(\[]([^()\[\]]+)[\)\]]")
        for niveau, gabarits in b.GABARITS_CALCUL_PRIORITES.items():
            for ident, gabarit in gabarits.items():
                for i in range(TIRAGES):
                    random.seed(i)
                    _, _, correction = gabarit(i % 4)
                    for etape in correction.split(" = "):
                        for morceau in groupes.findall(etape) + [etape]:
                            if not somme.match(morceau):
                                continue
                            jetons = morceau.split(" ")
                            total = float(jetons[0].replace(",", "."))
                            for signe, valeur in zip(jetons[1::2], jetons[2::2]):
                                v = float(valeur.replace(",", "."))
                                total = total + v if signe == "+" else total - v
                                self.assertGreaterEqual(total, -1e-9, f"{ident} : {correction}")


class TestExercices(unittest.TestCase):
    def test_quatre_questions_par_niveau(self):
        for niveau in range(1, 7):
            for i in range(300):
                random.seed(i)
                ex = b.generer_priorites(niveau)
                champs = ex["champs_reponse"]
                self.assertIsNone(ex["reponse_attendue"])
                self.assertEqual(len(champs), 4)
                self.assertEqual([c["question"] for c in champs], [1, 2, 3, 4])
                self.assertEqual(len({c["id"] for c in champs}), 4)
                for c in champs:
                    self.assertEqual(c["type"], "nombre")
                    self.assertGreaterEqual(c["attendu"], 0)
                verifier_texte(self, ex["enonce"] + "\n" + ex["correction"])

    def test_calculs_n1_n5_distincts_et_trois_gabarits(self):
        for niveau in range(1, 6):
            for i in range(300):
                random.seed(i)
                ex = b.generer_priorites(niveau)
                lignes = ex["enonce"].split("\n\n")
                self.assertEqual(lignes[0], b.CONSIGNE_PRIORITES)
                self.assertEqual(len(set(lignes[1:])), 4)
                gabarits = {c["gabarit"] for c in ex["champs_reponse"]}
                # 3 modèles par niveau au lot 1, 5 depuis l'enrichissement : 4 tirés.
                self.assertEqual(len(gabarits), min(4, len(b.GABARITS_CALCUL_PRIORITES[niveau])))
                for ligne, champ in zip(lignes[1:], ex["champs_reponse"]):
                    expr = ligne.split(". ", 1)[1]
                    self.assertAlmostEqual(evaluer(expr), champ["attendu"], delta=1e-6)

    def test_problemes_n6_recalcules(self):
        """Chaque ligne de correction « x : calcul = résultat € » est recalculée."""
        vus = set()
        for i in range(TIRAGES * 3):
            random.seed(i)
            ex = b.generer_priorites(6)
            vus.add(ex["id"])
            if ex["id"] in NOUVEAUX_PROBLEMES_PRI:
                continue  # testés dans test_enrichissement_n1n6_20261205
            blocs = ex["correction"].split("\n\n")
            self.assertEqual(len(blocs), 4)
            for bloc, champ in zip(blocs, ex["champs_reponse"]):
                ligne = bloc.split("\n")[0]
                calcul = ligne.split(" : ", 1)[1].rstrip(".").replace(" €", "")
                expr, resultat = calcul.rsplit(" = ", 1)
                self.assertAlmostEqual(evaluer(expr), champ["attendu"], delta=1e-6)
                self.assertAlmostEqual(evaluer(resultat), champ["attendu"], delta=1e-6)
                self.assertEqual(champ["unite"], "€")
            for bloc in blocs:
                if "En une seule expression" in bloc:
                    expr, resultat = bloc.split(" : ", 2)[-1].rstrip(".").replace(" €", "").rsplit(" = ", 1)
                    self.assertAlmostEqual(evaluer(expr), evaluer(resultat), delta=1e-6)
        self.assertEqual(vus, set(b.GABARITS_PROBLEMES_PRIORITES))

    def test_variete(self):
        for niveau in range(1, 7):
            enonces = set()
            for i in range(200):
                random.seed(10_000 + i)
                enonces.add(b.generer_priorites(niveau)["enonce"])
            self.assertGreaterEqual(len(enonces), 190, f"N{niveau}")

    def test_saisie_commune(self):
        """Réponses tapées à la française : justes ; « d » : illisible."""
        for niveau in range(1, 7):
            random.seed(niveau)
            ex = b.generer_priorites(niveau)
            champs = ex["champs_reponse"]
            justes = {c["id"]: nombre_fr(c["attendu"]) for c in champs}
            self.assertTrue(all(s is True for _, s in ms.statuts_champs(champs, justes)))
            illisible = dict(justes, **{champs[0]["id"]: "d"})
            self.assertTrue(ms.saisies_invalides(champs, illisible))


class TestRaccordementApp(unittest.TestCase):
    def setUp(self):
        self.espace = fonctions_app(
            "generer_exercice", "_mathicap_correction_division_euclidienne",
            "_mc_calculs_en_ligne")

    def test_priorites_routees_vers_le_module(self):
        gen = self.espace["generer_exercice"]
        for type_ex, debut in (("Mes automatismes", 0), ("Je m'entraîne", 3)):
            for difficulte in (1, 2, 3):
                random.seed(difficulte)
                ex = gen("1. Opérations", "Priorités opératoires", difficulte, type_ex)
                self.assertEqual(len(ex["champs_reponse"]), 4)
                niveau = debut + difficulte
                self.assertTrue(ex["id"].startswith(f"N{niveau}-PRI"), ex["id"])

    def test_autres_parties_inchangees(self):
        """Lot 3 : les cinq parties du chapitre 1 sont migrées ; un autre
        chapitre garde le message « à développer »."""
        gen = self.espace["generer_exercice"]
        random.seed(1)
        ex = gen("2. Nombres relatifs", "Les nombres relatifs", 1, "Mes automatismes")
        self.assertTrue(ex["enonce"].startswith("Exercices à développer"))

    def test_affichage_calculs_en_ligne(self):
        en_ligne = self.espace["_mc_calculs_en_ligne"]
        gen = self.espace["generer_exercice"]
        for niveau in range(1, 6):
            random.seed(niveau)
            ex = b.generer_priorites(niveau)
            consigne, lignes = en_ligne(ex)
            self.assertEqual(consigne, b.CONSIGNE_PRIORITES)
            self.assertEqual(len(lignes), 4)
        self.assertIsNone(en_ligne(b.generer_priorites(6)))
        # Lot 3 : deux cases jumelles partagent une seule ligne de calcul.
        for i in range(50):
            random.seed(i)
            ex = b.generer_division_euclidienne(2)
            consigne, lignes = en_ligne(ex)
            self.assertEqual(consigne, b.CONSIGNE_EUCLIDIENNE)
            self.assertEqual(len(lignes), 4)

    def test_ancien_generateur_priorites_retire(self):
        self.assertNotIn('elif partie == "Priorités opératoires":', APP)
        self.assertIn("Calculs composés et problèmes simples — niveaux 4 à 6", APP)


if __name__ == "__main__":
    unittest.main()
