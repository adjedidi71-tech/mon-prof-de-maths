"""Lot 3 du référentiel N1-N9 (3 décembre 2026) : Division euclidienne,
multiples et diviseurs, et Distributivité simple.

Même exigence que les lots 1 et 2 :
- 4 questions par exercice ; la division euclidienne a deux cases jumelles
  (quotient, reste) qui comptent pour UNE question ;
- chaque réponse recalculée de façon indépendante à partir du texte affiché ;
- aucune valeur négative ; virgule ; signe « − » ; montants en euros ;
- chaque gabarit testé 1 000 fois.
"""
import math
import random
import re
import unittest

import banque_n1_n6 as b
from banque_n1_n6_enrichissement import NOUVEAUX_CALCULS

NOUVEAUX = {i for niveaux in NOUVEAUX_CALCULS.values() for g in niveaux.values() for i in g}
import mathicap_adaptatif as ma
import mathicap_diagnostic as md
import mathicap_saisie as ms
import mathicap_tableau_bilan as mt
import mathicap_unites as mu
from mathicap_format import nombre_fr
from test_lot1_n1_n6_priorites_20261202 import (TIRAGES, evaluer, fonctions_app,
                                                verifier_texte)
from test_lot2_decimaux_division_20261202 import verifier_expression, verifier_montants

NOMBRE = r"\d+(?:[ \u00a0\u202f]\d{3})*(?:,\d+)?"


def lire(texte):
    return float(re.sub(r"[ \u00a0\u202f]", "", texte).replace(",", "."))


def oracle_euclidienne(expr):
    """Réponse recalculée à partir du seul texte affiché à l'élève."""
    m = re.search(rf"Division euclidienne de ({NOMBRE}) par ({NOMBRE})$", expr)
    if m:
        n, d = int(lire(m[1])), int(lire(m[2]))
        return divmod(n, d)
    m = re.fullmatch(rf"Le plus petit multiple de (\d+) plus grand que ({NOMBRE})", expr)
    if m:
        k, n = int(m[1]), int(lire(m[2]))
        return next(x for x in range(n + 1, n + k + 1) if x % k == 0)
    m = re.fullmatch(rf"Le plus grand multiple de (\d+) plus petit que ({NOMBRE})", expr)
    if m:
        k, n = int(m[1]), int(lire(m[2]))
        return next(x for x in range(n - 1, 0, -1) if x % k == 0)
    m = re.fullmatch(r"Le plus grand reste possible dans une division euclidienne par (\d+)", expr)
    if m:
        return max(n % int(m[1]) for n in range(1000))
    m = re.fullmatch(r"Le chiffre à écrire à la place de ■ pour que (\d*■\d*) "
                     r"soit divisible par 9", expr)
    if m:
        possibles = [x for x in range(10) if int(m[1].replace("■", str(x))) % 9 == 0]
        assert len(possibles) == 1, (expr, possibles)
        return possibles[0]
    m = re.fullmatch(r"Le plus petit chiffre à écrire à la place de ■ pour que (\d*■\d*) "
                     r"soit divisible par 3", expr)
    if m:
        return min(x for x in range(10) if int(m[1].replace("■", str(x))) % 3 == 0)
    m = re.fullmatch(rf"Le dividende d'une division euclidienne de diviseur ({NOMBRE}), "
                     rf"de quotient ({NOMBRE}) et de reste ({NOMBRE})", expr)
    if m:
        d, q, r = (int(lire(x)) for x in m.groups())
        assert r < d, expr
        return next(n for n in range(d * q, d * q + d) if divmod(n, d) == (q, r))
    m = re.fullmatch(rf"Le plus petit nombre plus grand que ({NOMBRE}) "
                     r"divisible à la fois par (\d+) et par (\d+)", expr)
    if m:
        n, a, c = int(lire(m[1])), int(m[2]), int(m[3])
        return next(x for x in range(n + 1, n + 10_000) if x % a == 0 and x % c == 0)
    m = re.fullmatch(r"Le plus grand diviseur commun à (\d+) et (\d+)", expr)
    if m:
        a, c = int(m[1]), int(m[2])
        return max(k for k in range(1, a + 1) if a % k == 0 and c % k == 0)
    m = re.fullmatch(r"Le plus petit multiple commun à (\d+) et (\d+), autre que 0", expr)
    if m:
        a, c = int(m[1]), int(m[2])
        return next(x for x in range(1, a * c + 1) if x % a == 0 and x % c == 0)
    m = re.fullmatch(rf"Le seul nombre compris entre ({NOMBRE}) et ({NOMBRE}) "
                     r"multiple à la fois de (\d+) et de (\d+)", expr)
    if m:
        debut, fin, a, c = int(lire(m[1])), int(lire(m[2])), int(m[3]), int(m[4])
        trouves = [x for x in range(debut, fin + 1) if x % a == 0 and x % c == 0]
        assert len(trouves) == 1, (expr, trouves)
        return trouves[0]
    # Lot N3 (17/12/2026) : chiffre manquant pour deux critères, une seule réponse.
    m = re.fullmatch(r"Le chiffre à écrire à la place de ■ pour que (\d*■\d*) "
                     r"soit divisible par (\d) et par (\d)", expr)
    if m:
        a, c = int(m[2]), int(m[3])
        ok = [x for x in range(10) if not (m[1].startswith("■") and x == 0)
              and int(m[1].replace("■", str(x))) % (a * c // __import__("math").gcd(a, c)) == 0]
        assert len(ok) == 1, expr
        return ok[0]
    raise AssertionError(f"Texte non reconnu : {expr!r}")


class TestGabaritsEuclidienne(unittest.TestCase):
    def test_chaque_gabarit_1000_tirages(self):
        for niveau, gabarits in b.GABARITS_CALCUL_EUCLIDIENNE.items():
            for ident, gabarit in gabarits.items():
                if ident in NOUVEAUX:
                    continue  # testés dans test_enrichissement_n1n6_20261205
                with self.subTest(gabarit=ident):
                    for i in range(TIRAGES):
                        random.seed(i)
                        expr, valeur, correction = gabarit(i % 4)
                        texte = expr.split(". ")[-1] if expr.startswith("On donne") else expr
                        self.assertEqual(oracle_euclidienne(texte), valeur, expr)
                        if expr.startswith("On donne"):
                            # L'égalité donnée est vraie.
                            egalite = re.search(rf"On donne ({NOMBRE}) = (.+?)\. ", expr)
                            self.assertEqual(evaluer(egalite[1]), evaluer(egalite[2]))
                        if isinstance(valeur, tuple):
                            q, r = valeur
                            self.assertGreaterEqual(q, 0)
                            self.assertGreaterEqual(r, 0)
                            self.assertGreater(r, 0, expr)  # reste jamais nul (Amor, 3/12)
                            self.assertIn(f"quotient {nombre_fr(q)}, reste {nombre_fr(r)}. Vérification : ",
                                          correction)
                        else:
                            self.assertGreater(valeur, 0)
                            self.assertTrue(correction.endswith(
                                f"{nombre_fr(valeur)}."), correction)
                        verifier_texte(self, expr + "\n" + correction)

    def test_egalites_de_correction_exactes(self):
        """Toute égalité « a = b × q + r » écrite en correction est vraie."""
        egalite = re.compile(rf"({NOMBRE}) = ({NOMBRE}) × ({NOMBRE}) \+ ({NOMBRE})")
        for gabarits in b.GABARITS_CALCUL_EUCLIDIENNE.values():
            for ident, gabarit in gabarits.items():
                for i in range(300):
                    random.seed(i)
                    _, _, correction = gabarit(i % 4)
                    for n, d, q, r in egalite.findall(correction):
                        self.assertEqual(lire(n), lire(d) * lire(q) + lire(r), correction)

    def test_divisions_variees_dans_l_exercice(self):
        """Chaque niveau N1 à N5 propose au moins une division à cases jumelles."""
        for niveau in (1, 2, 3, 4, 5):
            jumelles = 0
            for i in range(200):
                random.seed(i)
                ex = b.generer_division_euclidienne(niveau)
                jumelles += any(c.get("jumelle") for c in ex["champs_reponse"])
            self.assertGreater(jumelles, 100, niveau)


    def test_n5_diviseur_et_multiple_communs(self):
        """Décision d'Amor (3/12) : en N5, avec de plus grands nombres qu'au QCM."""
        vus = {"diviseur": 0, "multiple": 0}
        for i in range(300):
            random.seed(i)
            ex = b.generer_division_euclidienne(5)
            for ligne in ex["enonce"].split("\n\n")[1:]:
                if "diviseur commun" in ligne:
                    vus["diviseur"] += 1
                if "multiple commun" in ligne:
                    vus["multiple"] += 1
            self.assertNotIn("■", ex["enonce"])
        self.assertTrue(all(v > 100 for v in vus.values()), vus)


class TestGabaritsDistributivite(unittest.TestCase):
    def test_chaque_gabarit_1000_tirages(self):
        for niveau, gabarits in b.GABARITS_CALCUL_DISTRIBUTIVITE.items():
            for ident, gabarit in gabarits.items():
                with self.subTest(gabarit=ident):
                    for i in range(TIRAGES):
                        random.seed(i)
                        expr, valeur, correction = gabarit(i % 4)
                        self.assertGreater(valeur, 0)
                        if expr.startswith("Sachant que "):
                            # N4 (5/12/2026) : « Sachant que …, alors … = … + … ».
                            donnees, egalite = expr[len("Sachant que "):].split(", alors ")
                            for donnee in donnees.split(" et "):
                                gauche, droite = donnee.split(" = ")
                                self.assertAlmostEqual(evaluer(gauche), evaluer(droite),
                                                       delta=1e-6)
                            verifier_expression(self, egalite, valeur)
                            self.assertTrue(correction.endswith(f"{nombre_fr(valeur)}."))
                            etapes = correction.split(". Le nombre manquant")[0].split(" = ")
                            for etape in etapes:
                                self.assertAlmostEqual(evaluer(etape), evaluer(etapes[0]),
                                                       delta=1e-6)
                        elif "…" in expr:
                            verifier_expression(self, expr, valeur)
                            self.assertTrue(correction.endswith(f"{nombre_fr(valeur)}."))
                        else:
                            calcul, *donnees = expr.split(", sachant que ")
                            # Les résultats donnés à l'élève sont exacts.
                            for donnee in " et ".join(donnees).split(" et ") if donnees else []:
                                gauche, droite = donnee.split(" = ")
                                self.assertAlmostEqual(evaluer(gauche), evaluer(droite),
                                                       delta=1e-6)
                            self.assertAlmostEqual(evaluer(calcul), valeur, delta=1e-6)
                            etapes = correction.split(" = ")
                            self.assertEqual(etapes[0], calcul)
                            for etape in etapes:
                                self.assertAlmostEqual(evaluer(etape), valeur, delta=1e-6)
                        verifier_texte(self, expr + "\n" + correction)

    def test_nombres_seulement(self):
        """Décision d'Amor (3/12) : pas de lettres dans la distributivité du chapitre 1."""
        for gabarits in b.GABARITS_CALCUL_DISTRIBUTIVITE.values():
            for gabarit in gabarits.values():
                for i in range(100):
                    random.seed(i)
                    expr, _, _ = gabarit(i % 4)
                    self.assertNotRegex(re.sub(r"[Ss]achant que|alors", "", expr), r"\b[a-z]\b")

    def test_n3_decimaux(self):
        for gabarit in b.GABARITS_CALCUL_DISTRIBUTIVITE[3].values():
            for i in range(200):
                random.seed(i)
                self.assertIn(",", gabarit(i % 4)[0])


PARTIES = {
    "EUC": (b.GABARITS_CALCUL_EUCLIDIENNE, b.GABARITS_PROBLEMES_EUCLIDIENNE,
            b.generer_division_euclidienne),
    "DIS": (b.GABARITS_CALCUL_DISTRIBUTIVITE, b.GABARITS_PROBLEMES_DISTRIBUTIVITE,
            b.generer_distributivite),
}


def oracle_probleme(ident, enonce):
    """Les 4 réponses d'un problème N6, recalculées depuis l'énoncé."""
    def euros(motif):
        return lire(re.search(motif, enonce)[1])

    if ident == "N6-EUC-P1":
        n, k = int(lire(re.search(rf"récolté ({NOMBRE}) melons", enonce)[1])), \
            int(re.search(r"caisses de (\d+) melons", enonce)[1])
        q, r = divmod(n, k)
        prix = int(re.search(r"caisse complète (\d+) €", enonce)[1])
        unite = int(re.search(r"melons restants (\d+) € l'un", enonce)[1])
        return [q, r, q * prix, q * k, q * prix + r * unite]
    if ident == "N6-EUC-P2":
        n = int(lire(re.match(rf"({NOMBRE}) élèves", enonce)[1]))
        t = int(re.search(r"compte (\d+) joueurs", enonce)[1])
        q, r = divmod(n, t)
        ballons = int(re.search(r"reçoit (\d+) ballons", enonce)[1])
        return [q, r, q * t, q * ballons, t - r]
    if ident == "N6-EUC-P3":
        billes = int(lire(re.search(rf"a ({NOMBRE}) billes", enonce)[1]))
        cartes = int(lire(re.search(rf"et ({NOMBRE}) cartes", enonce)[1]))
        a = int(re.search(r"invite (\d+) copains", enonce)[1])
        return [billes // a, billes % a, cartes / a, a - billes % a, a * (billes // a + 1)]
    if ident == "N6-DIS-P1":
        n = int(re.search(r"achète (\d+) tasses", enonce)[1])
        a = euros(rf"tasses à ({NOMBRE}) €")
        c = euros(rf"soucoupes à ({NOMBRE}) €")
        return [a + c, n * (a + c), n * a, n * c]
    if ident == "N6-DIS-P2":
        n = int(re.search(r"acheter (\d+) stylos", enonce)[1])
        p = euros(rf"stylos à ({NOMBRE}) €")
        rond = int(re.search(r"prix de (\d+) stylos", enonce)[1])
        billet = euros(rf"billet de ({NOMBRE}) €")
        return [rond * p, n * p, billet - n * p, (n + 2) * p]
    if ident == "N6-DIS-P3":
        n = int(re.match(r"(\d+) amis", enonce)[1])
        a = euros(rf"billet à ({NOMBRE}) €")
        c = euros(rf"boisson à ({NOMBRE}) €")
        return [n * a, n * c, n * (a + c), a + c]
    if ident == "N6-EUC-P4":
        n = int(lire(re.search(rf"({NOMBRE}) élèves prennent", enonce)[1]))
        c = int(re.search(r"Chaque car a (\d+) places", enonce)[1])
        q, r = divmod(n, c)
        prix = int(lire(re.search(rf"coûte ({NOMBRE}) €", enonce)[1]))
        return [q, r, q + 1, c - r, (q + 1) * prix]
    if ident == "N6-EUC-P5":
        a, c = map(int, re.search(r"toutes les (\d+) minutes, \w+ \w+ toutes les (\d+) minutes",
                                  enonce).groups())
        minutes = int(re.search(r"pendant \d h \((\d+) minutes\)", enonce)[1])
        m = next(k for k in range(1, a * c + 1) if k % a == 0 and k % c == 0)
        return [minutes // a, minutes // c, m, minutes // m]
    if ident == "N6-DIS-P4":
        n = int(re.search(r"Lila achète (\d+) paquets", enonce)[1])
        a = euros(rf"cahier à ({NOMBRE}) €")
        b = euros(rf"stylo à ({NOMBRE}) €")
        return [n * a + b, n * (a + b), n * (a + b) - (n * a + b), n * b]
    if ident == "N6-DIS-P5":
        n = int(re.search(r"achète (\d+) ballons", enonce)[1])
        p_ = euros(rf"ballons à ({NOMBRE}) €")
        r = euros(rf"remise de ({NOMBRE}) €")
        budget = euros(rf"dispose de ({NOMBRE}) €")
        return [p_ - r, n * (p_ - r), n * r, budget - n * (p_ - r)]
    raise AssertionError(ident)


class TestExercices(unittest.TestCase):
    def test_quatre_questions(self):
        for code, (calculs, _, generer) in PARTIES.items():
            for niveau in range(1, 7):
                for i in range(300):
                    random.seed(i)
                    ex = generer(niveau)
                    champs = ex["champs_reponse"]
                    self.assertIsNone(ex["reponse_attendue"])
                    self.assertEqual(len(ms.groupes_questions(champs)), 4)
                    self.assertEqual(sorted({c["question"] for c in champs}), [1, 2, 3, 4])
                    for c in champs:
                        self.assertEqual(c["type"], "nombre")
                        self.assertGreaterEqual(c["attendu"], 0)
                        if c["unite"]:
                            self.assertTrue(mu.unite_connue(c["unite"]), c["unite"])
                        if c.get("jumelle"):
                            self.assertIn(c["jumelle"], (f"calcul_{c['question']}",
                                                         f"question_{c['question']}"))
                    texte = ex["enonce"] + "\n" + ex["correction"]
                    verifier_texte(self, texte)
                    verifier_montants(self, texte)
                    if niveau <= 5:
                        lignes = ex["enonce"].split("\n\n")
                        self.assertEqual(len(lignes), 5)
                        self.assertEqual(len(set(lignes[1:])), 4)
                        self.assertEqual(len({c["gabarit"] for c in champs}),
                                         min(len(calculs[niveau]), 4))

    def test_problemes_n6_recalcules(self):
        for code, (_, problemes, generer) in PARTIES.items():
            vus = set()
            for i in range(TIRAGES * 3):
                random.seed(i)
                ex = generer(6)
                vus.add(ex["id"])
                attendus = oracle_probleme(ex["id"], ex["enonce"])
                self.assertEqual(len(ex["correction"].split("\n\n")), 4)
                self.assertEqual(len(ex["champs_reponse"]), len(attendus), ex["id"])
                for champ, attendu in zip(ex["champs_reponse"], attendus):
                    self.assertAlmostEqual(champ["attendu"], attendu, delta=1e-6, msg=ex["enonce"])
                    self.assertGreater(champ["attendu"], 0)
                # Chaque calcul « a op b = c » écrit en correction est exact.
                for ligne in ex["correction"].split("\n"):
                    calcul = ligne.split(" : ", 1)[-1].rstrip(".")
                    calcul = re.sub(r" (€|[a-zé]+)$", "", calcul)
                    if re.fullmatch(rf"{NOMBRE}(?: [×÷+−] \(?{NOMBRE}(?: [+−] {NOMBRE}\))?)+"
                                    rf"(?: = {NOMBRE}(?: [×÷+−] {NOMBRE})*)+", calcul):
                        etapes = calcul.split(" = ")
                        for etape in etapes[1:]:
                            self.assertAlmostEqual(evaluer(etapes[0]), evaluer(etape),
                                                   delta=1e-6, msg=ligne)
            self.assertEqual(vus, set(problemes), code)

    def test_variete(self):
        for code, (_, _, generer) in PARTIES.items():
            for niveau in range(1, 7):
                enonces = set()
                for i in range(200):
                    random.seed(30_000 + i)
                    enonces.add(generer(niveau)["enonce"])
                self.assertGreaterEqual(len(enonces), 190, f"{code} N{niveau}")


def _exercice_avec_jumelles():
    for i in range(100):
        random.seed(i)
        ex = b.generer_division_euclidienne(1)
        if any(c.get("jumelle") for c in ex["champs_reponse"]):
            return ex
    raise AssertionError("aucune division")


class TestCasesJumelles(unittest.TestCase):
    """Décision d'Amor (2/12) : quotient + reste = une seule question."""

    def setUp(self):
        self.ex = _exercice_avec_jumelles()
        self.champs = self.ex["champs_reponse"]
        self.justes = {c["id"]: nombre_fr(c["attendu"]) for c in self.champs}
        self.quotient = next(c for c in self.champs if c["id"].endswith("_quotient"))
        self.reste = next(c for c in self.champs if c["id"].endswith("_reste"))

    def test_tout_juste(self):
        bilan = ms.bilan_champs(self.champs, self.justes)
        self.assertEqual((bilan["bonnes"], bilan["total"], bilan["complet"]), (4, 4, True))

    def test_reste_faux_question_fausse(self):
        saisies = dict(self.justes, **{self.reste["id"]: str(self.reste["attendu"] + 1)})
        bilan = ms.bilan_champs(self.champs, saisies)
        self.assertEqual((bilan["bonnes"], bilan["total"]), (3, 4))
        # La correction reste case par case : seul le reste est faux.
        statuts = dict((c["id"], s) for c, s in ms.statuts_champs(self.champs, saisies))
        self.assertIs(statuts[self.quotient["id"]], True)
        self.assertIs(statuts[self.reste["id"]], False)

    def test_les_deux_faux_compte_une_seule_erreur(self):
        saisies = dict(self.justes, **{self.reste["id"]: "999", self.quotient["id"]: "999"})
        self.assertEqual(ms.bilan_champs(self.champs, saisies)["bonnes"], 3)

    def test_case_vide_reponse_manquante(self):
        saisies = dict(self.justes, **{self.reste["id"]: ""})
        bilan = ms.bilan_champs(self.champs, saisies)
        self.assertEqual((bilan["bonnes"], bilan["total"], bilan["complet"]), (3, 4, False))
        statuts = dict((c["id"], s) for c, s in ms.statuts_champs(self.champs, saisies))
        self.assertIs(statuts[self.reste["id"]], ms.MANQUANT)

    def test_saisie_illisible_bloque(self):
        saisies = dict(self.justes, **{self.quotient["id"]: "d"})
        self.assertTrue(ms.saisies_invalides(self.champs, saisies))
        self.assertTrue(ms.bilan_champs(self.champs, saisies)["invalides"])

    def test_diagnostic_compte_par_division(self):
        saisies = dict(self.justes, **{self.reste["id"]: "999"})
        bilan = md.premier_bilan(self.ex, {"champs": saisies})
        self.assertEqual((bilan["bonnes"], bilan["total"], bilan["complet"]), (3, 4, True))

    def test_tableau_et_analyse_par_question(self):
        saisies = dict(self.justes, **{self.reste["id"]: "999"})
        details = mt._details_verification(self.ex, saisies, 3)
        self.assertEqual(len(details), 4)
        self.assertEqual(sum(details), 3)
        self.assertFalse(details[self.reste["question"] - 1])
        questions, _, fiable = ma.questions_pedagogiques(self.ex, details)
        self.assertTrue(fiable)
        self.assertEqual([q["bonne"] for q in questions], details)

    def test_anciens_exercices_inchanges(self):
        """Sans cases jumelles, chaque case reste une question (séries anciennes)."""
        champs = [{"id": "quotient", "question": 1, "libelle": "Quotient",
                   "type": "nombre", "attendu": 7, "unite": ""},
                  {"id": "reste", "question": 1, "libelle": "Reste",
                   "type": "nombre", "attendu": 2, "unite": ""}]
        bilan = ms.bilan_champs(champs, {"quotient": "7", "reste": "3"})
        self.assertEqual((bilan["bonnes"], bilan["total"]), (1, 2))

    def test_saisie_commune(self):
        for code, (_, _, generer) in PARTIES.items():
            for niveau in range(1, 7):
                random.seed(niveau)
                ex = generer(niveau)
                champs = ex["champs_reponse"]
                justes = {c["id"]: nombre_fr(c["attendu"]) for c in champs}
                self.assertTrue(all(s is True for _, s in ms.statuts_champs(champs, justes)))

    def test_unites_lot3(self):
        for unite in ("caisses", "melons", "billes", "cartes", "élèves", "équipes"):
            self.assertTrue(mu.unite_connue(unite), unite)
        self.assertTrue(mu.unite_conforme("melon", "melons"))


class TestQcmLot3(unittest.TestCase):
    """Questions écartées des exercices, ajoutées au QCM (banque fixe)."""

    def test_nombre_de_diviseurs_et_oui_non(self):
        import ast
        import pathlib
        import mathicap_qcm_banque_plus as qp
        source = (pathlib.Path(__file__).resolve().parent / "mathicap_cours_qcm.py").read_text(
            encoding="utf-8")
        banque = ast.literal_eval(re.search(r"^QUESTION_BANK = (.*)$", source, re.M)[1])
        qp.enrichir_banque(banque)
        vocabulaire = [q for q in banque["euclidienne"] if q["id"].startswith("plus_e_vocab_")]
        self.assertEqual(len(vocabulaire), 12)
        for q in vocabulaire:
            n, x, y = map(int, re.match(r"On sait que (\d+) = (\d+) × (\d+)", q["question"]).groups())
            self.assertEqual(n, x * y)
            for indice, option in enumerate(q["options"]):
                a_, rel, b_ = re.fullmatch(
                    r"(\d+) est (un multiple de|un diviseur de|divisible par) (\d+)\.",
                    option).groups()
                a_, b_ = int(a_), int(b_)
                vraie = (a_ % b_ == 0) if rel != "un diviseur de" else (b_ % a_ == 0)
                self.assertEqual(vraie, indice == q["answer"], option)
        communs = [q for q in banque["euclidienne"]
                   if q["id"].startswith(("plus_e_divcom_", "plus_e_multcom_"))]
        self.assertEqual(len(communs), 12)
        for q in communs:
            x, y = map(int, re.search(r"à (\d+) et (\d+)", q["question"]).groups())
            self.assertLessEqual(max(x, y), 24)  # petits nombres au QCM
            self.assertEqual(len(set(q["options"])), 4)
            self.assertEqual(int(q["options"][q["answer"]]),
                             oracle_euclidienne(q["question"].replace("Quel est le", "Le")
                                                .replace(" ?", "")))
        ajouts = [q for q in banque["euclidienne"]
                  if q["id"].startswith(("plus_e_nbdiv_", "plus_e_ouinon_"))]
        self.assertEqual(len(ajouts), 22)  # + critère de 4 (27/12/2026)
        self.assertEqual(len({q["id"] for q in banque["euclidienne"]}),
                         len(banque["euclidienne"]))
        for q in ajouts:
            self.assertEqual(len(set(q["options"])), 4)
            bonne = q["options"][q["answer"]]
            m = re.fullmatch(r"Combien de diviseurs le nombre (\d+) a-t-il \?", q["question"])
            if m:
                n = int(m[1])
                self.assertEqual(int(bonne), sum(1 for k in range(1, n + 1) if n % k == 0))
                continue
            n, d = map(int, re.fullmatch(r"(\d+) est-il divisible par (\d+) \?",
                                         q["question"]).groups())
            self.assertEqual(bonne.startswith("Oui"), n % d == 0, q["question"])


class TestAToiDeJouer(unittest.TestCase):
    """Cours, « À toi de jouer » (demande d'Amor du 3/12) : l'indice guide sans
    donner le résultat ; la saisie suit la règle commune (mathicap_saisie)."""

    def setUp(self):
        import ast
        import pathlib
        self.source = (pathlib.Path(__file__).resolve().parent / "mathicap_cours_qcm.py"
                       ).read_text(encoding="utf-8")
        valeurs = {}
        for noeud in ast.parse(self.source).body:
            if isinstance(noeud, ast.Assign) and isinstance(noeud.targets[0], ast.Name):
                if noeud.targets[0].id in ("LESSONS", "INDICES_MICRO"):
                    valeurs[noeud.targets[0].id] = ast.literal_eval(noeud.value)
        self.lecons, self.indices = valeurs["LESSONS"], valeurs["INDICES_MICRO"]

    def test_indice_sans_la_reponse(self):
        self.assertEqual(set(self.indices), {l["id"] for l in self.lecons})
        for lecon in self.lecons:
            _, reponse, explication = lecon["micro"]
            indice = self.indices[lecon["id"]]
            self.assertNotEqual(indice, explication)
            self.assertNotRegex(indice, rf"(?<![\d,]){re.escape(reponse)}(?![\d,])", lecon["id"])
            self.assertEqual(ms.lire_nombre(reponse)[0], "valide")

    def test_saisie_commune(self):
        self.assertIn("lire_nombre(entree)", self.source)
        self.assertIn("MESSAGE_FORMAT", self.source)
        self.assertIn("INDICES_MICRO[notion]", self.source)
        self.assertNotIn("'Essaie encore. Indice : '+explication", self.source)
        self.assertEqual(ms.lire_nombre("z")[0], "invalide")
        self.assertEqual(ms.lire_nombre("8.35"), ("valide", 8.35))


class TestRaccordementApp(unittest.TestCase):
    def setUp(self):
        self.espace = fonctions_app("generer_exercice", "_mc_calculs_en_ligne",
                                    "_mc_ligne_calcul")

    def test_parties_routees(self):
        gen = self.espace["generer_exercice"]
        for partie, code in ((b.PARTIE_DIVISION_EUCLIDIENNE, "EUC"),
                             (b.PARTIE_DISTRIBUTIVITE, "DIS")):
            for type_ex, debut in (("Mes automatismes", 0), ("Je m'entraîne", 3)):
                for difficulte in (1, 2, 3):
                    if debut == 0 and difficulte in (1, 2):
                        # N1 et N2 par compétence (7/12 et 16/12/2026) :
                        # test_n1_competences_20261207.py, test_n2_competences_20261216.py
                        continue
                    random.seed(difficulte)
                    ex = gen("1. Opérations", partie, difficulte, type_ex)
                    self.assertTrue(ex["id"].startswith(f"N{debut + difficulte}-{code}"),
                                    ex["id"])

    def test_ligne_de_chaque_case(self):
        en_ligne = self.espace["_mc_calculs_en_ligne"]
        ligne = self.espace["_mc_ligne_calcul"]
        ex = _exercice_avec_jumelles()
        _, lignes = en_ligne(ex)
        for index, champ in enumerate(ex["champs_reponse"]):
            self.assertTrue(ligne(lignes, champ, index).startswith(f"{champ['question']}. "))

    def test_cinq_parties_migrees(self):
        self.assertEqual(set(b.GENERATEURS_PAR_PARTIE), {
            b.PARTIE_PRIORITES, b.PARTIE_DECIMAUX, b.PARTIE_DIVISION_DECIMAL,
            b.PARTIE_DIVISION_EUCLIDIENNE, b.PARTIE_DISTRIBUTIVITE})


if __name__ == "__main__":
    unittest.main()
