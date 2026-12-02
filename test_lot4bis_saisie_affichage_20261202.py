"""Lot 4 bis (2 décembre 2026) : saisies ambiguës, unités et écriture des nombres.

1. « 1.000 », « 7.160 » : écriture ambiguë, refusée sans être comptée.
2. Unités : dictionnaire commun (mathicap_unites), unité facultative, aucune
   forme fabriquée (« cristau », « cristals » refusés), message sans sanction.
3. Nombres ≥ 1 000 écrits « 19 600 » à la source (mathicap_format), sans
   changer valeurs, réponses attendues ni raisonnements.
"""
import ast
import pathlib
import random
import re
import unittest

import banque_priorites as banque
import mathicap_saisie as ms
from mathicap_diagnostic import premier_bilan
from mathicap_format import montant_fr, nombre_fr
from mathicap_unites import unite_conforme, unite_connue

RACINE = pathlib.Path(__file__).resolve().parent
APP = (RACINE / "app.py").read_text(encoding="utf-8")
CAPACITE = {1: 26, 2: 24, 3: 26}
NBSP = " "


def fonction_app(nom):
    arbre = ast.parse(APP)
    code = next(ast.get_source_segment(APP, n) for n in arbre.body
                if isinstance(n, ast.FunctionDef) and n.name == nom)
    espace = {k: getattr(ms, k) for k in dir(ms) if not k.startswith("__")}
    exec(code, espace)
    return espace[nom]


def tous_les_modeles(graine):
    etat = random.getstate()
    try:
        random.seed(graine)
        for d, cap in CAPACITE.items():
            yield from banque.generer_exercices_priorites(d, cap)
    finally:
        random.setstate(etat)


class TestSaisiesAmbigues(unittest.TestCase):
    def test_point_suivi_de_trois_chiffres(self):
        for saisie in ("1.000", "7.160", "12.500 €", "-1.000", "250.000"):
            with self.subTest(saisie=saisie):
                self.assertEqual(ms.analyser_saisie(saisie, "€"), ("invalide", None, ms.AMBIGU))

    def test_decimaux_non_ambigus_acceptes(self):
        cas = [("12.5", 12.5), ("20.8", 20.8), ("7.16", 7.16), ("0.125", 0.125),
               ("7,160", 7.16), ("1,000", 1.0), ("1 000.500", 1000.5), ("1,9000", 1.9)]
        for saisie, valeur in cas:
            with self.subTest(saisie=saisie):
                self.assertEqual(ms.lire_nombre(saisie, "€"), ("valide", valeur))

    def test_message_explicatif(self):
        message = ms.message_saisie_invalide({"unite": "€"}, ms.AMBIGU)
        self.assertIn("1 000", message)
        self.assertIn("virgule", message)


class TestUnites(unittest.TestCase):
    def test_toutes_les_unites_de_la_banque_sont_au_dictionnaire(self):
        unites = set()
        for graine in range(40):
            for ex in tous_les_modeles(21000 + graine):
                unites |= {c["unite"] for c in ex["champs_reponse"]
                           if c["type"] == "nombre"}
        self.assertNotIn(None, unites)
        self.assertEqual({u for u in unites if not unite_connue(u)}, set())

    def test_formes_admises(self):
        for ecrite, attendue in [("cristal", "cristaux"), ("cristaux", "cristaux"),
                                 ("coffre", "coffres"), ("rouleau", "rouleaux"),
                                 ("carreau", "carreaux"), ("Boites", "boîtes"),
                                 ("pieces", "pièces"), ("noeuds", "nœuds"),
                                 ("euros", "€"), ("minutes", "min"), ("min", "minutes"),
                                 ("litres", "L"), ("cl", "cL"), ("m2", "m²"), ("BD", "BD")]:
            with self.subTest(ecrite=ecrite, attendue=attendue):
                self.assertTrue(unite_conforme(ecrite, attendue))

    def test_formes_fabriquees_ou_fausses_refusees(self):
        for ecrite, attendue in [("crista", "cristaux"), ("cristau", "cristaux"),
                                 ("cristals", "cristaux"), ("rouleaus", "rouleaux"),
                                 ("m", "km"), ("kg", "g"), ("cm", "min"), ("€", "pièces")]:
            with self.subTest(ecrite=ecrite, attendue=attendue):
                self.assertFalse(unite_conforme(ecrite, attendue))
                self.assertEqual(ms.analyser_saisie(f"113 {ecrite}", attendue)[2], ms.UNITE)

    def test_unite_facultative_et_inconnue_exacte(self):
        self.assertEqual(ms.lire_nombre("113", "cristaux"), ("valide", 113))
        # Unité absente du dictionnaire : seule la forme exacte est admise.
        # (« bracelets » servait d'exemple jusqu'au lot 2, qui l'a ajouté au
        # dictionnaire ; « colliers » joue désormais ce rôle.)
        self.assertEqual(ms.lire_nombre("4 colliers", "colliers"), ("valide", 4))
        self.assertEqual(ms.lire_nombre("4 collier", "colliers")[0], "invalide")
        self.assertIn("cristaux", ms.message_saisie_invalide({"unite": "cristaux"}, ms.UNITE))

    def test_p8_m03_unite_renseignee(self):
        ex = banque.generer_modele_p8_jeu_video(seed=3)
        revise = next(e for e in tous_les_modeles(21500) if e["id"] == "P8-M03")
        self.assertEqual(revise["champs_reponse"][3]["unite"], "pièces")
        self.assertIsInstance(ex, dict)


class TestMemeReactionPrincipalSimilaire(unittest.TestCase):
    def test_saisies_ambigues_et_unites(self):
        sim = fonction_app("_mc_sim_evaluer")
        rng = random.Random(9)
        for ex in tous_les_modeles(22000):
            for _ in range(5):
                saisies = {}
                for c in ex["champs_reponse"]:
                    if c["type"] == "nombre":
                        v = c["attendu"]
                        saisies[c["id"]] = rng.choice([
                            f"{v} {c['unite']}", f"{v}{c['unite'][:-1]}", "1.000",
                            f"{v}.250", str(v), f"{v} cristals"])
                    elif c["type"] == "choix":
                        saisies[c["id"]] = c["attendu"]
                invalides = ms.saisies_invalides(ex["champs_reponse"], saisies)
                resultat = sim(ex, {"type": "banque", "champs": saisies})
                diag = premier_bilan(ex, {"champs": saisies})
                with self.subTest(modele=ex["id"], saisies=saisies):
                    self.assertEqual(resultat is None, bool(invalides))
                    self.assertTrue(all(m in (ms.FORMAT, ms.AMBIGU, ms.UNITE) for _, m in invalides))
                    if invalides:
                        self.assertFalse(diag["complet"])
                    else:
                        self.assertEqual(resultat["bonnes"], diag["bonnes"])


class TestEcritureDesNombres(unittest.TestCase):
    def test_fonction_commune(self):
        self.assertEqual(nombre_fr(19600), f"19{NBSP}600")
        self.assertEqual(nombre_fr(999), "999")
        self.assertEqual(nombre_fr(1234567), f"1{NBSP}234{NBSP}567")
        self.assertEqual(nombre_fr(6.6), "6,6")
        self.assertEqual(nombre_fr(1000.5), f"1{NBSP}000,5")
        self.assertEqual(nombre_fr(-4.5), "−4,5")
        self.assertEqual(montant_fr(12.9), "12,90")
        self.assertEqual(montant_fr(15), "15")

    def test_aucun_nombre_de_quatre_chiffres_sans_espace(self):
        sans_espace = re.compile(r"(?<![\d,. ])\d{4,}(?![\d,])")
        for graine in range(30):
            for ex in tous_les_modeles(23000 + graine):
                for partie in ("enonce", "correction"):
                    with self.subTest(modele=ex["id"], partie=partie, graine=graine):
                        self.assertNotRegex(ex[partie], sans_espace)
                for c in ex["champs_reponse"]:
                    self.assertNotRegex(c["libelle"], sans_espace)

    def test_valeurs_internes_inchangees(self):
        """Les réponses attendues restent des nombres ; le texte seul change."""
        for ex in tous_les_modeles(24000):
            for c in ex["champs_reponse"]:
                if c["type"] == "nombre":
                    self.assertIsInstance(c["attendu"], (int, float))

    def test_formatage_a_la_source_sans_remplacement_global(self):
        source = (RACINE / "banque_priorites.py").read_text(encoding="utf-8")
        self.assertIn("from mathicap_format import nombre_fr", source)
        self.assertNotIn("_mc_typographie_nombres", APP)


if __name__ == "__main__":
    unittest.main()
