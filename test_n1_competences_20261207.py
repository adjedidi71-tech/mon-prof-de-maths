"""N1 du chapitre 1 par compétence (décisions d'Amor du 7 décembre 2026).

Vérifie banque_n1_competences.py et son raccordement :
- un exercice = une compétence, 4 questions étiquetées ;
- au plus 2 opérations du même type par question (Priorités : 2 opérations
  différentes, jamais 3) ;
- entiers < 100, décimaux à 1 chiffre après la virgule, résultats positifs
  à 2 décimales au plus ;
- chaque réponse recalculée par un oracle indépendant du texte affiché ;
- la correction donne une explication et retombe sur la réponse ;
- pas de Distributivité en N1 ; série sans compétence en double ;
- 1 000 tirages par gabarit.
"""
import random
import re
import unittest

import banque_trous

import banque_n1_competences as n1
import banque_n1_n6 as b
from test_lot1_n1_n6_priorites_20261202 import evaluer, fonctions_app, verifier_texte

TIRAGES = 1000
CALCULS = {"N1-ADD": "+", "N1-SOU": "−", "N1-MUL": "×", "N1-P10": None,
           "N1-DIV": "÷", "N1-PRI": None}
NOMBRE = r"\d+(?:[  ]\d{3})*(?:,\d+)?"


def nombres(texte):
    return [float(x.replace(" ", "").replace(" ", "").replace(",", "."))
            for x in re.findall(NOMBRE, texte)]


def operateurs(expr):
    return re.findall(r"[+−×÷]", expr)


def oracle_texte(expr):
    """Réponse recalculée depuis la phrase affichée (compétences non calculatoires)."""
    m = re.fullmatch(r"Division euclidienne de (\d+) par (\d+)", expr)
    if m:
        return divmod(int(m[1]), int(m[2]))
    m = re.fullmatch(r"Le plus (petit|grand) chiffre à écrire à la place de … pour que (\d)… "
                     r"soit divisible par (\d)", expr)
    if m:
        ok = [u for u in range(10) if (10 * int(m[2]) + u) % int(m[3]) == 0]
        return min(ok) if m[1] == "petit" else max(ok)
    m = re.fullmatch(r"Combien de ces nombres sont divisibles par (\d+) : ([\d, ]+)", expr)
    if m:
        k = int(m[1])
        return sum(int(x) % k == 0 for x in m[2].split(", "))
    m = re.fullmatch(r"Le chiffre à écrire à la place de … pour que …(\d) soit divisible par 9", expr)
    if m:
        ok = [d for d in range(1, 10) if (10 * d + int(m[1])) % 9 == 0]
        assert len(ok) == 1, expr
        return ok[0]
    m = re.fullmatch(r"Le plus petit multiple de (\d) plus grand que (\d+)", expr)
    if m:
        k, n = int(m[1]), int(m[2])
        return next(x for x in range(n + 1, 1000) if x % k == 0)
    m = re.fullmatch(r"Le plus grand multiple de (\d) plus petit que (\d+)", expr)
    if m:
        k, n = int(m[1]), int(m[2])
        return next(x for x in range(n - 1, 0, -1) if x % k == 0)
    m = re.fullmatch(r"Le plus (petit|grand) multiple de (\d) qui a deux chiffres", expr)
    if m:
        k = int(m[2])
        ok = [x for x in range(10, 100) if x % k == 0]
        return min(ok) if m[1] == "petit" else max(ok)
    m = re.fullmatch(r"Complète : (\d+) = (\d) × …", expr)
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
        for code, competence in n1.COMPETENCES_N1.items():
            for ident, gabarit in competence["gabarits"].items():
                with self.subTest(gabarit=ident):
                    for i in range(TIRAGES):
                        random.seed(i)
                        expr, valeur, correction = gabarit(i % 4)
                        verifier_texte(self, expr + "\n" + correction)
                        if code in CALCULS:
                            self._calcul(code, expr, valeur, correction)
                        else:
                            self.assertEqual(oracle_texte(expr), valeur, expr)
                            if code == "N1-EUC":
                                q, r = valeur
                                n, d = nombres(expr)
                                self.assertLess(n, 100)
                                self.assertTrue(2 <= d <= 10)
                                self.assertGreater(r, 0, "reste jamais nul")
                                self.assertIn(f"quotient {q}, reste {r}", correction)
                            else:
                                self.assertGreater(valeur, 0, "réponse jamais 0")
                                self.assertTrue(correction.endswith(f"Réponse : {valeur}."))
                                self.assertTrue(all(x < 100 for x in nombres(expr)), expr)

    def _calcul(self, code, expr, valeur, correction):
        self.assertAlmostEqual(evaluer(expr), valeur, delta=1e-9)
        self.assertGreater(valeur, 0)
        self.assertNotRegex(_fr_val(valeur), r",\d{3}", "au plus 2 décimales")
        ops = operateurs(expr)
        self.assertTrue(1 <= len(ops) <= 2, expr)
        if code == "N1-PRI":
            self.assertEqual(len(ops), 2, expr)
            self.assertEqual(len({o in "×÷" for o in ops}), 2, f"priorité : {expr}")
        else:
            self.assertEqual(len(set(ops)), 1, f"même type : {expr}")
            if CALCULS[code]:
                self.assertEqual(ops[0], CALCULS[code], expr)
        # Petits nombres : entiers < 100 (sauf 10, 100, 1 000), 1 décimale.
        for texte in re.findall(NOMBRE, expr):
            if "," in texte:
                self.assertEqual(len(texte.split(",")[1]), 1, expr)
            elif code != "N1-P10" or texte.replace(" ", "") not in ("10", "100", "1000"):
                self.assertLess(nombres(texte)[0], 100, expr)
        # Explication puis chaîne de calcul qui retombe sur la réponse.
        self.assertRegex(correction, r"^[A-Z]", "explication en tête")
        debut = correction.rfind(expr + " = ")
        if debut < 0:
            # Test d'Amor du 16/12/2026 : l'entier peut être réécrit « 9,0 » dans le calcul.
            debut = correction.rfind(re.sub(r"^(\d+)", r"\1,0", expr) + " = ")
        self.assertGreaterEqual(debut, 0, correction)
        chaine = correction[debut:].rstrip(".").split(". ")[0]
        for etape in chaine.split(" = "):
            self.assertAlmostEqual(evaluer(etape), valeur, delta=1e-9, msg=correction)


def _fr_val(valeur):
    return b._fr(valeur)


class TestExercices(unittest.TestCase):
    def test_un_exercice_une_competence(self):
        for code, competence in n1.COMPETENCES_N1.items():
            with self.subTest(competence=code):
                for i in range(300):
                    random.seed(i)
                    ex = n1.generer_competence(code)
                    self.assertEqual(ex["mathicap_competence"], code)
                    self.assertEqual(ex["mathicap_partie"], competence["partie"])
                    questions = {c["question"] for c in ex["champs_reponse"]}
                    self.assertEqual(questions, {1, 2, 3, 4})
                    self.assertTrue(all(c["competence"] == code for c in ex["champs_reponse"]))
                    # Une question à trou dans les exercices de calcul (Amor, 17/12/2026).
                    trou = banque_trous.TROUS_N1.get(code)
                    permis = set(competence["gabarits"]) | ({trou[0]} if trou else set())
                    self.assertTrue(all(c["gabarit"] in permis for c in ex["champs_reponse"]))
                    self.assertEqual(sum(g == (trou or ("",))[0] for g in ex["mathicap_gabarits"]),
                                     1 if trou else 0)
                    lignes = [l for l in ex["enonce"].split("\n\n")[1:]]
                    self.assertEqual(len(set(lignes)), 4, "pas de question en double")
                    attendus = min(4, len(competence["gabarits"]) + (1 if trou else 0))
                    self.assertEqual(len(set(ex["mathicap_gabarits"])), attendus)
                    verifier_texte(self, ex["enonce"] + "\n" + ex["correction"])

    def test_serie_sans_doublon_ni_distributivite(self):
        for i in range(500):
            random.seed(i)
            for nombre in range(1, 6):
                serie = n1.generer_serie(nombre)
                codes = [e["mathicap_competence"] for e in serie]
                self.assertEqual(len(serie), nombre)
                self.assertEqual(len(set(codes)), nombre)
                self.assertNotIn(b.PARTIE_DISTRIBUTIVITE, [e["mathicap_partie"] for e in serie])

    def test_toutes_les_competences_tirees(self):
        vues = set()
        for i in range(200):
            random.seed(i)
            vues |= {e["mathicap_competence"] for e in n1.generer_serie(3)}
        self.assertEqual(vues, set(n1.COMPETENCES_N1))

    def test_liste_validee(self):
        self.assertEqual(len(n1.COMPETENCES_N1), 10)
        self.assertEqual(n1.competences_de(b.PARTIE_DECIMAUX),
                         ["N1-ADD", "N1-SOU", "N1-MUL", "N1-P10"])
        self.assertEqual(n1.competences_de(b.PARTIE_DIVISION_DECIMAL), ["N1-DIV"])
        self.assertEqual(n1.competences_de(b.PARTIE_DIVISION_EUCLIDIENNE),
                         ["N1-EUC", "N1-DVB", "N1-MLT", "N1-DVS"])
        self.assertEqual(n1.competences_de(b.PARTIE_PRIORITES), ["N1-PRI"])
        self.assertEqual(n1.competences_de(b.PARTIE_DISTRIBUTIVITE), [])


class TestRaccordement(unittest.TestCase):
    def test_generer_n1_par_partie(self):
        self.assertIsNone(b.generer(b.PARTIE_DISTRIBUTIVITE, 1))
        for partie in n1.PARTIES_N1:
            for i in range(50):
                random.seed(i)
                ex = b.generer(partie, 1)
                self.assertIn(ex["mathicap_competence"], n1.competences_de(partie))

    def test_app_generer_exercice_n1(self):
        espace = fonctions_app("generer_exercice")
        gen = espace["generer_exercice"]
        for partie in n1.PARTIES_N1:
            ex = gen("1. Opérations", partie, 1, "Mes automatismes")
            self.assertIn(ex["mathicap_competence"], n1.competences_de(partie))
        # N2 et « Je m'entraîne » N4 inchangés.
        self.assertTrue(gen("1. Opérations", b.PARTIE_PRIORITES, 2, "Mes automatismes")["id"]
                        .startswith("N2-PRI"))
        self.assertTrue(gen("1. Opérations", b.PARTIE_PRIORITES, 1, "Je m'entraîne")["id"]
                        .startswith("N4-PRI"))

    def test_app_serie_et_similaire(self):
        app = (b.__file__ and open("app.py", encoding="utf-8").read())
        self.assertIn("_mc_banque_n1_competences.generer_serie(\n                    nombre, _mc_sac_tirage(), comptes=_mc_comptes_tirage(chapitre, 1),\n                    deja_vues=_mc_questions_vues(chapitre, 1))", app)
        self.assertIn('exercice.get("mathicap_competence") in _mc_banque_n1_competences.COMPETENCES_N1',
                      app)


    def test_p10_une_seule_formulation(self):
        """Test d'Amor du 16/12/2026 : même règle pour × et ÷ par 10, 100, 1 000,
        que le nombre soit entier ou décimal (les chiffres changent de rang)."""
        for gab in (n1.p10_g1, n1.p10_g2, n1.p10_g3, n1.p10_g4):
            for _ in range(TIRAGES):
                expr, _rep, expl = gab(1)
                with self.subTest(gabarit=gab.__name__, expr=expr):
                    sens = "gauche" if "×" in expr else "droite"
                    self.assertRegex(expl, r"^(Multiplier|Diviser) par [\d\s]+ : chaque chiffre "
                                           r"se décale de \d rangs? vers la " + sens + r"\.")
                    for interdit in ("virgule", "ajoute", "avance", "recule"):
                        self.assertNotIn(interdit, expl)
                    resultat = expl.rsplit("= ", 1)[1].rstrip(".")
                    zeros_utiles = resultat.startswith("0") or re.sub(r"\s", "", resultat).endswith("0")
                    self.assertEqual("rangs vides par des zéros" in expl, zeros_utiles)

    def test_ecriture_transformee_visible(self):
        """Test d'Amor du 16/12/2026 : l'écriture transformée (9 = 9,0) apparaît
        dans le calcul, et décimal ÷ entier suit la méthode du produit."""
        for gab in (n1.add_g2, n1.sou_g2, n1.div_g2):
            for _ in range(TIRAGES):
                expr, _rep, expl = gab(1)
                n = expr.split(" ")[0]
                with self.subTest(gabarit=gab.__name__, expr=expr):
                    self.assertIn(f"On écrit {n} = {n},0", expl)
                    self.assertIn(f": {n},0 ", expl)
        for gab in (n1.div_g1, n1.div_g2):
            for _ in range(TIRAGES):
                expr, rep, expl = gab(1)
                with self.subTest(gabarit=gab.__name__, expr=expr):
                    self.assertIn("On divise sans la virgule : ", expl)
                    self.assertIn("donc 1 dans le quotient", expl)
                    for interdit in ("place la virgule", "on continue", "ne tombe pas juste"):
                        self.assertNotIn(interdit, expl)
                    m = re.search(r"sans la virgule : (\d+) ÷ (\d) = (\d+)", expl)
                    self.assertEqual(int(m[1]) // int(m[2]), int(m[3]))
                    self.assertEqual(int(m[1]) % int(m[2]), 0)
                    self.assertAlmostEqual(int(m[3]) / 10, float(rep))
        for gab in (n1.mul_g1, n1.mul_g2):
            for _ in range(TIRAGES):
                expr, rep, expl = gab(1)
                with self.subTest(gabarit=gab.__name__, expr=expr):
                    if float(rep) == int(float(rep)):
                        self.assertTrue(expl.endswith(f"= {int(float(rep))},0 = {int(float(rep))}."), expl)

if __name__ == "__main__":
    unittest.main()
