"""Enrichissement N1-N6 (5 décembre 2026) : 47 nouveaux modèles
(banque_n1_n6_enrichissement.py), branchés dans les dictionnaires de banque_n1_n6.

Chaque réponse est recalculée à partir du seul texte affiché à l'élève.
"""
import math
import random
import re
import unittest

import banque_n1_n6 as b
import banque_n1_n6_enrichissement as e
import mathicap_saisie as ms
import mathicap_unites as mu
from test_lot1_n1_n6_priorites_20261202 import evaluer, verifier_texte

TIRAGES = 1000
NOMBRE = r"\d+(?:[   ]\d{3})*(?:,\d+)?"
ANCIENS = {
    "PRI": (b.GABARITS_CALCUL_PRIORITES, b.GABARITS_PROBLEMES_PRIORITES),
    "DEC": (b.GABARITS_CALCUL_DECIMAUX, b.GABARITS_PROBLEMES_DECIMAUX),
    "DIV": (b.GABARITS_CALCUL_DIVISION_DECIMAL, b.GABARITS_PROBLEMES_DIVISION_DECIMAL),
    "EUC": (b.GABARITS_CALCUL_EUCLIDIENNE, b.GABARITS_PROBLEMES_EUCLIDIENNE),
    "DIS": (b.GABARITS_CALCUL_DISTRIBUTIVITE, b.GABARITS_PROBLEMES_DISTRIBUTIVITE),
}


def lire(texte):
    return float(re.sub(r"[   ]", "", texte).replace(",", "."))


def deux_decimales(test, valeur, msg=None):
    test.assertAlmostEqual(valeur * 100, round(valeur * 100), delta=1e-6, msg=msg)


def oracle_euc(expr):
    """Réponses des nouveaux modèles de division euclidienne, par force brute."""
    m = re.fullmatch(rf"Division euclidienne de ({NOMBRE}) par ({NOMBRE})", expr)
    if m:
        return divmod(int(lire(m[1])), int(lire(m[2])))
    m = re.fullmatch(rf"Le plus petit multiple de (\d+) plus grand que ({NOMBRE})", expr)
    if m:
        k, n = int(m[1]), int(lire(m[2]))
        return next(x for x in range(n + 1, n + k + 1) if x % k == 0)
    m = re.fullmatch(r"Le plus petit chiffre à écrire à la place de ■ pour que (\S+) "
                     r"soit divisible par 3", expr)
    if m:
        return next(x for x in range(10) if int(m[1].replace("■", str(x))) % 3 == 0)
    m = re.fullmatch(rf"Le plus grand nombre plus petit que ({NOMBRE}), divisible par "
                     rf"(\d+) et par (\d+)", expr)
    if m:
        n, a, c = int(lire(m[1])), int(m[2]), int(m[3])
        return next(x for x in range(n - 1, 0, -1) if x % a == 0 and x % c == 0)
    m = re.fullmatch(r"Le plus petit multiple commun, autre que 0, à (\d+), (\d+) et (\d+)", expr)
    if m:
        a, c, d = map(int, m.groups())
        return next(x for x in range(1, a * c * d + 1) if x % a == 0 and x % c == 0 and x % d == 0)
    raise AssertionError(expr)


class TestNombreDeModeles(unittest.TestCase):
    def test_25_par_niveau_sans_doublon(self):
        # Reclassement validé par Amor le 16/12/2026 : N2-PRI-G5 passe en N3
        # (N3-PRI-G6) ; N3-EUC-G2 et N3-EUC-G4 deviennent la compétence N2-DVB
        # (banque_n2_competences.py). Le N2 est tiré par compétence.
        deplaces = {"N2-PRI-G5": (3, "N3-PRI-G6")}
        # Lot N3 (17/12/2026) : la Division euclidienne N3 est remplacée par les
        # 5 modèles de banque_n3_euclidienne.py.
        import banque_n3_euclidienne as n3
        self.assertEqual(b.GABARITS_CALCUL_EUCLIDIENNE[3], n3.GABARITS_N3)
        attendus = {1: 25, 2: 24, 3: 26, 4: 25, 5: 25}
        for niveau in range(1, 6):
            total = 0
            for partie, (calculs, _) in ANCIENS.items():
                nouveaux = e.NOUVEAUX_CALCULS[partie].get(niveau, {})
                # Branchés une seule fois, sans écraser un ancien modèle.
                for ident, gabarit in nouveaux.items():
                    if ident in deplaces:
                        niv, nouvel = deplaces[ident]
                        self.assertIs(calculs[niv][nouvel], gabarit)
                    elif ident.startswith("N3-EUC"):
                        self.assertIs(calculs[niveau][ident], n3.GABARITS_N3[ident])
                    else:
                        self.assertIs(calculs[niveau][ident], gabarit)
                total += len(calculs[niveau])
            self.assertEqual(total, attendus[niveau], f"N{niveau}")
        problemes = {"PRI": b.GABARITS_PROBLEMES_PRIORITES, "DEC": b.GABARITS_PROBLEMES_DECIMAUX,
                     "DIV": b.GABARITS_PROBLEMES_DIVISION_DECIMAL}
        for partie, nouveaux in e.NOUVEAUX_PROBLEMES.items():
            for ident, gabarit in nouveaux.items():
                self.assertIs(problemes[partie][ident], gabarit)
        total = sum(len(p) for _, p in ANCIENS.values())
        self.assertEqual(total, 25, "N6")


class TestCalculs(unittest.TestCase):
    def test_chaque_modele_1000_tirages(self):
        for partie, niveaux in e.NOUVEAUX_CALCULS.items():
            for niveau, gabarits in niveaux.items():
                for ident, gabarit in gabarits.items():
                    exprs = set()
                    with self.subTest(modele=ident):
                        for i in range(TIRAGES):
                            random.seed(i)
                            expr, valeur, correction = gabarit(i % 4)
                            exprs.add(expr)
                            self.assertNotIn("…", expr, "pas de points à remplir")
                            verifier_texte(self, expr + "\n" + correction)
                            if partie == "EUC":
                                self.assertEqual(oracle_euc(expr), valeur, expr)
                                if isinstance(valeur, tuple):
                                    self.assertGreater(valeur[1], 0, "reste nul")
                                    q, r = valeur
                                    self.assertIn(f"quotient {b._fr(q)}, reste {b._fr(r)}.",
                                                  correction)
                                else:
                                    self.assertTrue(correction.endswith(f"Réponse : {b._fr(valeur)}."))
                                    self.assertGreater(valeur, 0)
                                continue
                            self.assertGreater(valeur, 0)
                            deux_decimales(self, valeur, expr)
                            self.assertAlmostEqual(evaluer(expr), valeur, delta=1e-6, msg=expr)
                            etapes = correction.split(" = ")
                            self.assertEqual(etapes[0], expr)
                            for etape in etapes:
                                self.assertAlmostEqual(evaluer(etape), valeur, delta=1e-6,
                                                       msg=correction)
                        self.assertGreater(len(exprs), 50, ident)


def oracle_probleme(ident, enonce):
    def n(motif):
        return lire(re.search(motif, enonce)[1])
    if ident == "N6-PRI-P4":
        m, v, d = n(rf"a joué ({NOMBRE}) matchs"), n(r": (\d+) victoires"), n(r"(\d+) matchs nuls")
        obj = n(r"au moins (\d+) points")
        return [m - v - d, 3 * v, 3 * v + d, obj - 3 * v - d]
    if ident == "N6-PRI-P5":
        na, pa = n(r"vend (\d+) billets adultes"), n(r"adultes à (\d+) €")
        ne, pe = n(r"et (\d+) billets enfants"), n(r"enfants à (\d+) €")
        t = na * pa + ne * pe
        return [na * pa, ne * pe, t, t / 4]
    if ident == "N6-DEC-P4":
        lo, la = n(rf"mesure ({NOMBRE}) m de long"), n(rf"et ({NOMBRE}) m de large")
        po, prix = n(rf"portail de ({NOMBRE}) m"), n(r"coûte (\d+) € le mètre")
        per = 2 * (lo + la)
        return [lo + la, per, per - po, (per - po) * prix]
    if ident == "N6-DEC-P5":
        lit, prix = n(r"contient (\d+) L"), n(rf"coûte ({NOMBRE}) €")
        nb, rem = n(r"fait (\d+) pleins"), n(r"coûte (\d+) centimes de moins") / 100
        return [lit * prix, nb * lit * prix, prix - rem, lit * rem]
    if ident == "N6-DIV-P4":
        pers, f, l = n(r"pour (\d+) personnes"), n(rf"faut ({NOMBRE}) kg"), n(rf"et ({NOMBRE}) L")
        sac = n(rf"sac de ({NOMBRE}) kg")
        autres = n(r"3\. Quelle quantité de farine faut-il pour (\d+) personnes")
        return [f / pers, l / pers, autres * f / pers, sac / f]
    if ident == "N6-DIV-P5":
        d, t = n(rf"parcourt ({NOMBRE}) km à vélo"), n(rf"en ({NOMBRE}) h,")
        h, autre = n(r"2\. Quelle distance parcourt-elle en (\d+) h"), n(rf"pour parcourir ({NOMBRE}) km")
        sem = n(r"km (\d+) fois")
        v = d / t
        return [v, h * v, autre / v, sem * t]
    raise AssertionError(ident)


class TestProblemes(unittest.TestCase):
    def test_problemes_recalcules(self):
        for gabarits in e.NOUVEAUX_PROBLEMES.values():
            for ident, gabarit in gabarits.items():
                enonces = set()
                with self.subTest(probleme=ident):
                    for i in range(3 * TIRAGES):
                        random.seed(i)
                        enonce, correction, champs = gabarit()
                        enonces.add(enonce)
                        self.assertEqual(len(champs), 4)
                        self.assertFalse(any(c.get("jumelle") for c in champs), "pas de SQ en N6")
                        self.assertEqual(len(correction.split("\n\n")), 4)
                        attendus = oracle_probleme(ident, enonce)
                        for champ, attendu in zip(champs, attendus):
                            self.assertAlmostEqual(champ["attendu"], attendu, delta=1e-6, msg=enonce)
                            self.assertGreater(champ["attendu"], 0)
                            deux_decimales(self, champ["attendu"], enonce)
                            if champ["unite"]:
                                self.assertTrue(mu.unite_connue(champ["unite"]), champ["unite"])
                        # Chaque bloc de correction : « libellé : calcul = résultat unité. »
                        for bloc, champ in zip(correction.split("\n\n"), champs):
                            calcul = bloc.split("\n")[0].split(" : ", 1)[1].rstrip(".")
                            calcul = re.sub(r" (€|[a-zA-Z]+)$", "", calcul)
                            expr, resultat = calcul.rsplit(" = ", 1)
                            self.assertAlmostEqual(evaluer(expr), champ["attendu"], delta=1e-6, msg=bloc)
                            self.assertAlmostEqual(lire(resultat), champ["attendu"], delta=1e-6, msg=bloc)
                        texte = enonce + "\n" + correction
                        verifier_texte(self, texte)
                        self.assertNotRegex(texte, r",00 €|(?<![\d,])\d+,\d €")
                        # Deux questions n'ont pas la même réponse.
                        self.assertEqual(len({c["attendu"] for c in champs}), 4, enonce)
                    self.assertGreater(len(enonces), 500, ident)


class TestExercicesFusionnes(unittest.TestCase):
    """Exercices réels : anciens et nouveaux modèles tirés ensemble."""

    def test_exercices_complets(self):
        for partie, (calculs, _) in ANCIENS.items():
            for niveau in range(1, 6):
                gabarits = calculs[niveau]
                vus = set()
                for i in range(500):
                    random.seed(i)
                    ex = b._exercice_calcul(niveau, gabarits, "Calcule :", f"N{niveau}-{partie}")
                    champs = ex["champs_reponse"]
                    self.assertEqual(len(ms.groupes_questions(champs)), 4)
                    vus.update(c["gabarit"] for c in champs)
                    lignes = [l for l in ex["enonce"].split("\n") if re.match(r"\d\. ", l)]
                    self.assertEqual(len(lignes), len({l[3:] for l in lignes}))
                self.assertEqual(vus, set(gabarits), f"{partie} N{niveau}")


if __name__ == "__main__":
    unittest.main()
