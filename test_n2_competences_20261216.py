"""N2 du chapitre 1 par compétence (décision d'Amor du 16 décembre 2026).

Vérifie banque_n2_competences.py et son raccordement :
- un exercice = une compétence, 4 questions étiquetées (comme en N1) ;
- 11 compétences : les 10 du N1 et la Distributivité ;
- au plus 2 opérations du même type par question ; Priorités : exactement
  2 opérations, avec une parenthèse ou une division ;
- nombres de l'énoncé < 1 000 (sauf 1 000 lui-même), au plus 2 décimales,
  réponses positives ;
- chaque réponse recalculée par un oracle indépendant du texte affiché ;
- chaque correction commence par une explication et retombe sur la réponse ;
- reclassement validé : N2-PRI-G5 → N3-PRI-G6 ; N3-EUC-G2 et G4 → N2-DVB ;
- 1 000 tirages par gabarit.
"""
import random
import re
import unittest

import banque_trous

import banque_n1_n6 as b
import banque_n2_competences as n2
from test_lot1_n1_n6_priorites_20261202 import evaluer, fonctions_app, verifier_texte

TIRAGES = 1000
OPERATIONS = {"N2-ADD": "+", "N2-SOU": "−", "N2-MUL": "×", "N2-DIV": "÷"}
CALCULS = ("N2-ADD", "N2-SOU", "N2-MUL", "N2-P10", "N2-DIV", "N2-PRI", "N2-DIS")
NOMBRE = r"\d+(?:[   ]\d{3})*(?:,\d+)?"


def lire(texte):
    return float(re.sub(r"[   ]", "", texte).replace(",", "."))


def nombres(texte):
    return [lire(x) for x in re.findall(NOMBRE, texte)]


def oracle_texte(expr):
    """Réponse recalculée depuis la phrase affichée."""
    m = re.fullmatch(rf"({NOMBRE}) × … = ({NOMBRE})", expr)
    if m:
        return round(lire(m[2]) / lire(m[1]))
    m = re.fullmatch(rf"({NOMBRE}) ÷ … = ({NOMBRE})", expr)
    if m:
        return round(lire(m[1]) / lire(m[2]))
    m = re.fullmatch(rf"({NOMBRE}) ÷ ({NOMBRE}) = ({NOMBRE}) ÷ …", expr)
    if m:
        return round(lire(m[3]) * lire(m[2]) / lire(m[1]), 6)
    m = re.fullmatch(r"(?:On donne .*\. )?Division euclidienne de (" + NOMBRE + r") par (\d+)", expr)
    if m:
        return divmod(int(lire(m[1])), int(m[2]))
    m = re.fullmatch(r"Le plus grand reste possible dans une division euclidienne par (\d+)", expr)
    if m:
        return int(m[1]) - 1
    m = re.fullmatch(r"(?:Le |Le plus petit )chiffre à écrire à la place de ■ pour que (\d*■\d*) "
                     r"soit divisible par (\d)", expr)
    if m:
        ok = [x for x in range(10) if int(m[1].replace("■", str(x))) % int(m[2]) == 0]
        if expr.startswith("Le chiffre"):
            assert len(ok) == 1, expr
        return min(ok)
    m = re.fullmatch(r"Combien de ces nombres sont divisibles par (\d+) : ([\d, ]+)", expr)
    if m:
        return sum(int(x) % int(m[1]) == 0 for x in m[2].split(", "))
    m = re.fullmatch(r"Le plus petit multiple de (\d+) plus grand que (\d+)", expr)
    if m:
        k, n = int(m[1]), int(m[2])
        return next(x for x in range(n + 1, 2000) if x % k == 0)
    m = re.fullmatch(r"Le plus grand multiple de (\d+) plus petit que (\d+)", expr)
    if m:
        k, n = int(m[1]), int(m[2])
        return next(x for x in range(n - 1, 0, -1) if x % k == 0)
    m = re.fullmatch(r"Le plus (petit|grand) multiple de (\d+) qui a trois chiffres", expr)
    if m:
        ok = [x for x in range(100, 1000) if x % int(m[2]) == 0]
        return min(ok) if m[1] == "petit" else max(ok)
    m = re.fullmatch(r"Complète : (\d+) = (\d+) × …", expr)
    if m:
        n, k = int(m[1]), int(m[2])
        assert n % k == 0
        return n // k
    m = re.fullmatch(r"Le plus grand diviseur de (\d+) autre que \1", expr)
    if m:
        n = int(m[1])
        return max(d for d in range(1, n) if n % d == 0)
    m = re.fullmatch(r"Le plus petit diviseur de (\d+) plus grand que 1", expr)
    if m:
        n = int(m[1])
        return min(d for d in range(2, n + 1) if n % d == 0)
    raise AssertionError(f"Phrase inconnue : {expr}")


class TestGabarits(unittest.TestCase):
    def test_chaque_gabarit_1000_tirages(self):
        for code, competence in n2.COMPETENCES_N2.items():
            for ident, gabarit in competence["gabarits"].items():
                with self.subTest(gabarit=ident):
                    for i in range(TIRAGES):
                        random.seed(i)
                        expr, valeur, correction = gabarit(i % 4)
                        verifier_texte(self, expr + "\n" + correction)
                        self.assertNotRegex(b._fr(valeur) if not isinstance(valeur, tuple) else "",
                                            r",\d{3}", "au plus 2 décimales")
                        # Nombres de l'énoncé : moins de 1 000 (1 000 permis en × et ÷ par 1 000).
                        for x in nombres(expr):
                            self.assertTrue(x < 1000 or (code == "N2-P10" and x == 1000)
                                            or (code == "N2-P10" and "… =" in expr), expr)
                        if "…" in expr or code not in CALCULS:
                            self.assertEqual(oracle_texte(expr), valeur, expr)
                        else:
                            self._calcul(code, expr, valeur, correction)
                        if isinstance(valeur, tuple):
                            q, r = valeur
                            self.assertGreater(r, 0, "reste jamais nul")
                            self.assertIn(f"quotient {q}, reste {r}", correction)
                        else:
                            self.assertGreater(valeur, 0, "réponse jamais 0")

    def _calcul(self, code, expr, valeur, correction):
        self.assertAlmostEqual(evaluer(expr), valeur, delta=1e-9)
        ops = re.findall(r"[+−×÷]", expr)
        if code == "N2-PRI":
            self.assertEqual(len(ops), 2, expr)
            self.assertTrue("(" in expr or "÷" in expr, expr)
            self.assertRegex(correction, r"^On calcule d'abord la (parenthèse|division) : ")
        elif code == "N2-DIS":
            self.assertTrue(set(ops) <= {"+", "−", "×"}, expr)
        else:
            self.assertTrue(1 <= len(ops) <= 2, expr)
            self.assertEqual(len(set(ops)), 1, f"même type : {expr}")
            if code in OPERATIONS:
                self.assertEqual(ops[0], OPERATIONS[code], expr)
            self.assertRegex(correction, r"^[A-Z]", "explication en tête")
        # Une chaîne « … = … » de la correction retombe sur la réponse, et
        # chacune de ses étapes vaut la réponse.
        chaines = []
        for morceau in re.split(r"\. |: ", correction.rstrip(".")):
            etapes = morceau.split(" = ")
            if len(etapes) > 1:
                try:
                    if abs(evaluer(etapes[-1]) - valeur) < 1e-9:
                        chaines.append(etapes)
                except ValueError:
                    pass
        self.assertTrue(chaines, correction)
        for etape in chaines[0]:
            self.assertAlmostEqual(evaluer(etape), valeur, delta=1e-9, msg=correction)


class TestPieges(unittest.TestCase):
    """Le N2 est la même opération qu'en N1, avec un piège (décision du 16/12/2026)."""

    def _tirages(self, gabarit, n=500):
        for i in range(n):
            random.seed(i)
            yield gabarit(i % 4)

    def test_longueurs_differentes(self):
        for gab in (n2.add_g1, n2.sou_g2, n2.sou_g3):
            for expr, _v, _c in self._tirages(gab):
                longueurs = {len(t.split(",")[1]) if "," in t else 0 for t in re.findall(NOMBRE, expr)}
                self.assertEqual(longueurs, {1, 2}, expr)

    def test_somme_entiere_et_resultat_sous_1(self):
        for _e, v, c in self._tirages(n2.add_g2):
            self.assertIsInstance(v, int)
            self.assertIn(",00 = ", c)
        for _e, v, _c in self._tirages(n2.sou_g3):
            self.assertTrue(0 < v < 1)

    def test_zero_dans_le_quotient(self):
        for _e, (q, _r), _c in self._tirages(n2.euc_g3):
            self.assertIn("0", str(q))

    def test_multiple_strict(self):
        """Au moins un tirage où le nombre donné est lui-même un multiple."""
        vus = sum("est un multiple de" in c for _e, _v, c in self._tirages(n2.mlt_g2))
        self.assertGreater(vus, 100)


class TestExercices(unittest.TestCase):
    def test_un_exercice_une_competence(self):
        for code, competence in n2.COMPETENCES_N2.items():
            with self.subTest(competence=code):
                for i in range(300):
                    random.seed(i)
                    ex = n2.generer_competence(code)
                    self.assertEqual(ex["mathicap_competence"], code)
                    self.assertEqual(ex["mathicap_partie"], competence["partie"])
                    self.assertEqual({c["question"] for c in ex["champs_reponse"]}, {1, 2, 3, 4})
                    self.assertTrue(all(c["competence"] == code for c in ex["champs_reponse"]))
                    # Une question à trou dans les exercices de calcul (Amor, 17/12/2026).
                    trou = banque_trous.TROUS_N2.get(code)
                    permis = set(competence["gabarits"]) | ({trou[0]} if trou else set())
                    self.assertTrue(all(c["gabarit"] in permis for c in ex["champs_reponse"]))
                    self.assertEqual(sum(g == (trou or ("",))[0] for g in ex["mathicap_gabarits"]),
                                     1 if trou else 0)
                    lignes = ex["enonce"].split("\n\n")[1:]
                    self.assertEqual(len(set(lignes)), 4, "pas de question en double")
                    self.assertEqual(len(set(ex["mathicap_gabarits"])),
                                     min(4, len(competence["gabarits"]) + (1 if trou else 0)))
                    verifier_texte(self, ex["enonce"] + "\n" + ex["correction"])

    def test_serie_sans_doublon(self):
        for i in range(300):
            random.seed(i)
            for nombre in range(1, 8):
                codes = [e["mathicap_competence"] for e in n2.generer_serie(nombre)]
                self.assertEqual(len(codes), nombre)
                self.assertEqual(len(set(codes)), nombre)

    def test_toutes_les_competences_tirees(self):
        vues = set()
        for i in range(200):
            random.seed(i)
            vues |= {e["mathicap_competence"] for e in n2.generer_serie(3)}
        self.assertEqual(vues, set(n2.COMPETENCES_N2))

    def test_liste_validee(self):
        self.assertEqual(len(n2.COMPETENCES_N2), 11)
        self.assertEqual(n2.competences_de(b.PARTIE_DECIMAUX),
                         ["N2-ADD", "N2-SOU", "N2-MUL", "N2-P10"])
        self.assertEqual(n2.competences_de(b.PARTIE_DIVISION_DECIMAL), ["N2-DIV"])
        self.assertEqual(n2.competences_de(b.PARTIE_DIVISION_EUCLIDIENNE),
                         ["N2-EUC", "N2-DVB", "N2-MLT", "N2-DVS"])
        self.assertEqual(n2.competences_de(b.PARTIE_PRIORITES), ["N2-PRI"])
        self.assertEqual(n2.competences_de(b.PARTIE_DISTRIBUTIVITE), ["N2-DIS"])
        for competence in n2.COMPETENCES_N2.values():
            self.assertGreaterEqual(len(competence["gabarits"]), 3)


class TestReclassement(unittest.TestCase):
    def test_n2_pri_g5_passe_en_n3(self):
        self.assertNotIn("N2-PRI-G5", b.GABARITS_CALCUL_PRIORITES[2])
        gab = b.GABARITS_CALCUL_PRIORITES[3]["N3-PRI-G6"]
        for i in range(200):
            random.seed(i)
            expr = gab(i % 4)[0]
            self.assertEqual(len(re.findall(r"[+−×÷]", expr)), 3, expr)

    def test_divisibilite_quitte_le_n3(self):
        # Lot N3 (17/12/2026) : le N3 n'a plus de critère seul ; il combine deux
        # critères (banque_n3_euclidienne.py).
        import banque_n3_euclidienne as n3
        self.assertEqual(b.GABARITS_CALCUL_EUCLIDIENNE[3], n3.GABARITS_N3)
        for i in range(100):
            random.seed(i)
            enonce = b.generer(b.PARTIE_DIVISION_EUCLIDIENNE, 3)["enonce"]
            self.assertNotRegex(enonce, r"soit divisible par \d\n|soit divisible par \d$")


class TestRaccordement(unittest.TestCase):
    def test_generer_n2_par_partie(self):
        for partie in n2.PARTIES_N2:
            for i in range(50):
                random.seed(i)
                ex = b.generer(partie, 2)
                self.assertIn(ex["mathicap_competence"], n2.competences_de(partie))

    def test_app_generer_exercice_n2(self):
        gen = fonctions_app("generer_exercice")["generer_exercice"]
        for partie in n2.PARTIES_N2:
            ex = gen("1. Opérations", partie, 2, "Mes automatismes")
            self.assertIn(ex["mathicap_competence"], n2.competences_de(partie))
        # N3 et « Je m'entraîne » N5 inchangés.
        self.assertTrue(gen("1. Opérations", b.PARTIE_PRIORITES, 3, "Mes automatismes")["id"]
                        .startswith("N3-PRI"))
        self.assertTrue(gen("1. Opérations", b.PARTIE_PRIORITES, 2, "Je m'entraîne")["id"]
                        .startswith("N5-PRI"))

    def test_app_serie_et_similaire(self):
        with open("app.py", encoding="utf-8") as f:
            app = f.read()
        self.assertIn("_mc_banque_n2_competences.generer_serie(\n                    nombre, _mc_sac_tirage(), comptes=_mc_comptes_tirage(chapitre, 2),\n                    deja_vues=_mc_questions_vues(chapitre, 2))", app)
        self.assertIn('exercice.get("mathicap_competence") in _mc_banque_n2_competences.COMPETENCES_N2',
                      app)


if __name__ == "__main__":
    unittest.main()


class TestRotation(unittest.TestCase):
    """Test d'Amor du 16/12/2026 : tirage déséquilibré. Tirage en rotation."""

    def test_toutes_les_competences_avant_un_retour(self):
        for mod, total in ((n2, 11), (__import__("banque_n1_competences"), 10)):
            for graine in range(200):
                random.seed(graine)
                sac = {}
                codes = []
                for _ in range(4):
                    codes += [e["mathicap_competence"] for e in mod.generer_serie(3, sac)]
                self.assertEqual(len(set(codes[:total])), total)

    def test_modeles_a_tour_de_role(self):
        for code, competence in n2.COMPETENCES_N2.items():
            random.seed(1)
            sac = {}
            vus = []
            n = len(competence["gabarits"])
            # Avec une question à trou, 3 questions par exercice viennent des modèles.
            par_exercice = 3 if code in banque_trous.TROUS_N2 else 4
            for _ in range(n):  # n exercices : chaque modèle `par_exercice` fois
                vus += n2.generer_competence(code, sac)["mathicap_gabarits"]
            self.assertEqual(set(vus.count(g) for g in competence["gabarits"]), {par_exercice}, code)

    def test_piocher_sans_doublon(self):
        sac = {}
        for _ in range(100):
            tirage = b.piocher(sac, "x", "abcde", 4)
            self.assertEqual(len(set(tirage)), 4)


class TestReglesDivisibilite(unittest.TestCase):
    """Test d'Amor du 17/12/2026 : chaque essai rappelle la règle du cours, et
    on s'arrête au premier diviseur trouvé."""

    def test_regle_et_arret(self):
        import banque_n1_competences as n1
        for gab in (n2.dvs_g2, n2.dvs_g3, n1.dvs_g2, n1.dvs_g3):
            for i in range(500):
                random.seed(i)
                expr, valeur, correction = gab(i % 4)
                n = int(re.search(r"de (\d+)", expr)[1])
                p = min(d for d in range(2, n) if n % d == 0)
                with self.subTest(gabarit=gab.__name__, expr=expr):
                    self.assertIn("chiffre des unités", correction)
                    if p > 3:
                        self.assertIn("pas divisible par 3", correction)
                    self.assertIn(f"donc {n} est divisible par {p}", correction)
                    self.assertEqual(correction.count(f"donc {n} est divisible"), 1)
                    self.assertNotIn(f"divisible par {p + 1}", correction.split(f"divisible par {p}")[-1])
