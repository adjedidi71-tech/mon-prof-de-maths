"""Lot 4 (2 décembre 2026) : saisie des réponses et corrections pédagogiques.

A. Une seule règle de lecture des nombres (mathicap_saisie) pour l'exercice
   principal, les exercices similaires et le premier résultat du diagnostic ;
   une saisie illisible n'est ni comptée ni enregistrée ; les bilans
   historiques sont relus avec la règle de l'époque.
B. Corrections rédactionnelles validées par l'utilisateur (P7-M15, P9-M09,
   P8-M05, P8-M07, P8-M22, P8-M26, signe moins, résultats négatifs).
"""
import ast
import pathlib
import random
import re
import unittest

import banque_priorites as banque
import mathicap_saisie as ms
from mathicap_diagnostic import premier_bilan
from mathicap_tableau_bilan import _details_verification

RACINE = pathlib.Path(__file__).resolve().parent
APP = (RACINE / "app.py").read_text(encoding="utf-8")
CAPACITE = {1: 26, 2: 24, 3: 26}


def fonctions_app(*noms):
    """Extrait des fonctions pures d'app.py (sans lancer Streamlit)."""
    arbre = ast.parse(APP)
    code = [ast.get_source_segment(APP, n) for n in arbre.body
            if isinstance(n, ast.FunctionDef) and n.name in noms]
    assert len(code) == len(noms)
    espace = {name: getattr(ms, name) for name in dir(ms) if not name.startswith("__")}
    espace["_mc_groupes_questions"] = ms.groupes_questions
    exec("\n\n".join(code), espace)
    return [espace[n] for n in noms]


SIM_EVALUER, SIM_STATUTS, _RETOURS = fonctions_app(
    "_mc_sim_evaluer", "_mc_sim_statuts_par_question", "_mc_retours_par_question")


def tous_les_modeles(graine):
    etat = random.getstate()
    try:
        random.seed(graine)
        for d, cap in CAPACITE.items():
            yield from banque.generer_exercices_priorites(d, cap)
    finally:
        random.setstate(etat)


class TestLectureNombres(unittest.TestCase):
    def test_saisies_acceptees(self):
        cas = [("1 000", "€", 1000), ("1 000", "€", 1000), ("1 000,5", "€", 1000.5),
               ("12,90 €", "€", 12.9), ("12.9€", "€", 12.9), ("12,9", "€", 12.9),
               ("4,5km", "km", 4.5), ("7 minutes", "min", 7), ("7 min", "minutes", 7),
               ("3 cristal", "cristaux", 3), ("1 boîte", "boîtes", 1), ("5 m2", "m²", 5),
               ("60 cl", "cL", 60), ("6,6 litres", "L", 6.6), ("12 euros", "€", 12),
               ("3 noeuds", "nœuds", 3), ("  42 ", None, 42), ("0", "€", 0)]
        for saisie, unite, valeur in cas:
            with self.subTest(saisie=saisie, unite=unite):
                self.assertEqual(ms.lire_nombre(saisie, unite), ("valide", valeur))

    def test_negatifs_conserves_pour_les_futurs_chapitres(self):
        self.assertEqual(ms.lire_nombre("-4"), ("valide", -4))
        self.assertEqual(ms.lire_nombre("−4,5 €", "€"), ("valide", -4.5))
        self.assertEqual(ms.lire_nombre("- 1 000"), ("valide", -1000))

    def test_saisies_invalides(self):
        for saisie, unite in [("d", "€"), ("e", None), ("12,90 km", "€"), ("12 5", "€"),
                              ("12,", "€"), ("12e3", "€"), ("1,000.5", "€"), ("4 m", "km"),
                              ("3 €", None), ("3 €", ""), ("douze", "€")]:
            with self.subTest(saisie=saisie, unite=unite):
                self.assertEqual(ms.lire_nombre(saisie, unite)[0], "invalide")

    def test_vides(self):
        for saisie in (None, "", "   ", "Choisir...", "Choisir…"):
            self.assertEqual(ms.lire_nombre(saisie, "€"), ("vide", None))


class TestMemeReactionPrincipalSimilaireDiagnostic(unittest.TestCase):
    """Même saisie => même statut, même score, même blocage partout."""

    def saisies_variees(self, ex, rng):
        saisies = {}
        for c in ex["champs_reponse"]:
            if c["type"] == "nombre":
                v = c["attendu"]
                juste = (f"{v:,}".replace(",", " ").replace(".", ",") if isinstance(v, int)
                         else f"{v:.2f}".replace(".", ","))
                choix = rng.choice(["juste", "juste_unite", "faux", "lettre", "vide", "autre_unite"])
                saisies[c["id"]] = {
                    "juste": juste, "juste_unite": f"{juste} {c.get('unite', '')}".strip(),
                    "faux": str(v + 1), "lettre": "d", "vide": "",
                    "autre_unite": f"{juste} heures",
                }[choix]
            elif c["type"] == "choix":
                saisies[c["id"]] = rng.choice([c["attendu"], *c["options"], "Choisir..."])
        return saisies

    def test_76_modeles_saisies_identiques(self):
        rng = random.Random(4)
        vus = set()
        for graine in range(6):
            for ex in tous_les_modeles(11000 + graine):
                vus.add(ex["id"])
                for _ in range(4):
                    saisies = self.saisies_variees(ex, rng)
                    champs = ex["champs_reponse"]
                    # Exercice principal (app.py) : blocage puis statuts_champs.
                    bloque = bool(ms.saisies_invalides(champs, saisies))
                    statuts = ms.statuts_champs(champs, saisies)
                    bonnes_principal = sum(1 for _, s in statuts if s is True)
                    # Exercice similaire (app.py) et premier résultat du diagnostic.
                    sim = SIM_EVALUER(ex, {"type": "banque", "champs": saisies})
                    diag = premier_bilan(ex, {"champs": saisies})
                    with self.subTest(modele=ex["id"], saisies=saisies):
                        self.assertEqual(sim is None, bloque)
                        self.assertEqual(
                            SIM_STATUTS(ex, {"champs": saisies}),
                            [(c.get("libelle", "Question"), s, "") for c, s in statuts])
                        if not bloque:
                            self.assertEqual(sim, {"bonnes": bonnes_principal, "total": len(statuts)})
                        self.assertEqual(diag["bonnes"], bonnes_principal)
                        if bloque:
                            self.assertFalse(diag["complet"])  # jamais « autonome »
        self.assertEqual(len(vus), 76)

    def test_app_bloque_avant_sauvegarde_et_diagnostic(self):
        debut = APP.index("verification_effectuee = clic_verifier and not masquer_resultats")
        bloc = APP[debut:APP.index("bilan_verifie = {", debut)]
        self.assertLess(bloc.index("saisies_invalides(exercice[\"champs_reponse\"]"),
                        bloc.index("sauvegarder_reponse("))
        self.assertLess(bloc.index("_mc_afficher_saisies_invalides(invalides)"),
                        bloc.index("_mc_diag_enregistrer("))
        # Statuts par la règle commune : bilan_champs et _mc_retours_par_question
        # (qui appelle statuts_champs) ; une ligne par question depuis le 3/12.
        self.assertIn("bilan_champs(", bloc)
        self.assertIn("_mc_retours_par_question(", bloc)
        self.assertIn("statuts_champs(", APP[APP.index("def _mc_retours_par_question"):][:1500])
        variante = APP[APP.index("donnees = _mc_sim_saisies(identifiant, exercice)"):]
        variante = variante[:variante.index("_mc_sim_evaluer(exercice, donnees)")]
        self.assertIn("saisies_invalides(", variante)

    def test_aucune_conversion_dupliquee(self):
        for fichier in ("app.py", "mathicap_diagnostic.py", "mathicap_tableau_bilan.py"):
            source = (RACINE / fichier).read_text(encoding="utf-8")
            with self.subTest(fichier=fichier):
                self.assertNotIn('replace(",", ".")', source)


class TestBilansHistoriques(unittest.TestCase):
    def setUp(self):
        self.ex = next(e for e in tous_les_modeles(12000) if e["id"] == "P7-M19")
        self.champs = [c for c in self.ex["champs_reponse"] if c["type"] != "texte_libre"]

    def saisies(self, premiere):
        s = {c["id"]: (c["attendu"] if c["type"] == "choix" else str(c["attendu"]))
             for c in self.champs}
        s[self.champs[0]["id"]] = premiere
        return s

    def test_evenement_ancien_relu_avec_la_regle_de_l_epoque(self):
        attendu = self.champs[0]["attendu"]
        ancien = self.saisies(f"{attendu} €")  # compté faux avant le 2/12/2026
        n = len(self.champs)
        self.assertEqual(_details_verification(self.ex, ancien, n - 1)[0], False)
        self.assertEqual(_details_verification(self.ex, ancien, n)[0], True)

    def test_lettre_historique_reste_lisible(self):
        n = len(self.champs)
        details = _details_verification(self.ex, self.saisies("d"), n - 1)
        self.assertEqual(details[0], False)
        self.assertFalse(premier_bilan(self.ex, {"champs": self.saisies("d")})["complet"])


class TestCorrectionsPedagogiques(unittest.TestCase):
    NEGATIF = re.compile(r"= ?\**[-−]\d|\(-\d|[-−] ?\(-|^[-−]\d", re.M)
    DIFFERENCE = re.compile(r"\((\d+) − (\d+) × (\d+)\)")

    def test_aucun_resultat_negatif_ni_tiret_dans_les_corrections(self):
        for graine in range(25):
            for ex in tous_les_modeles(13000 + graine):
                texte = ex["enonce"] + "\n" + ex["correction"]
                with self.subTest(modele=ex["id"], graine=graine):
                    self.assertNotRegex(texte, r"[\d)] - [\d(]")
                    for m in self.DIFFERENCE.finditer(ex["correction"]):
                        self.assertGreaterEqual(int(m[1]) - int(m[2]) * int(m[3]), 0)
                    self.assertNotRegex(ex["correction"], self.NEGATIF)
                    self.assertTrue(all(c["attendu"] >= 0 for c in ex["champs_reponse"]
                                        if c["type"] == "nombre"))

    def test_p9_m12_benefice_actuel_jamais_negatif(self):
        """Décision du 2/12/2026 : tirages négatifs régénérés, 0 € admis."""
        for graine in range(1, 1500):
            ex = banque.generer_modele_p9_m12(seed=graine)
            champs = ex["champs_reponse"]
            with self.subTest(graine=graine):
                self.assertEqual(len(champs), 5)
                self.assertGreaterEqual(champs[1]["attendu"], 0)
                self.assertLessEqual(champs[4]["attendu"], champs[2]["attendu"])  # Q5 faisable
                self.assertEqual(champs[3]["attendu"], self.objectif(ex) - champs[1]["attendu"])
        self.assertEqual(banque.generer_modele_p9_m12(seed=77), banque.generer_modele_p9_m12(seed=77))
        source = (RACINE / "banque_priorites.py").read_text(encoding="utf-8")
        self.assertIn("if v(2)<0:", source)  # strictement négatif : 0 € reste admis

    @staticmethod
    def objectif(ex):
        return int(re.search(r"bénéfice total à au moins (\d+) €", ex["enonce"])[1])

    def test_p7_m15_scene_supplementaire(self):
        for graine in range(30):
            random.seed(graine)
            ex = banque.generer_modele_p7_repetitions()
            self.assertIn("4. Combien de fois peut-on répéter entièrement cette scène "
                          "supplémentaire dans le temps restant ?", ex["enonce"])
            self.assertNotIn("dernière scène dans le temps", ex["enonce"])
            self.assertIn("scène supplémentaire", ex["correction"])

    def test_p9_m09_jamais_zero_chassis_offert(self):
        zero = 0
        for graine in range(1, 400):
            ex = banque.generer_modele_p9_drones(seed=graine)
            self.assertNotIn("gratuitement 0 ", ex["enonce"])
            if "partenaire offre" not in ex["enonce"]:
                zero += 1
                self.assertNotIn("D'autres châssis", ex["enonce"])
                self.assertNotIn("et offertes", ex["enonce"])
                self.assertNotIn("+ 0 =", ex["correction"])
        self.assertGreater(zero, 0)

    def test_p8_m05_sans_negatif_et_deux_decimales(self):
        sens = set()
        for graine in range(1, 300):
            ex = banque.generer_modele_p8_jeu_piste(seed=graine)
            texte = ex["enonce"] + ex["correction"]
            self.assertNotRegex(texte, r"(?<![\d,])\d+,\d(?!\d)")
            self.assertNotRegex(ex["correction"], self.NEGATIF)
            r4 = ex["correction"].split("**Réponse 4")[1].split("**Réponse 5")[0]
            if "Il manque" in r4:
                sens.add("manque")
            else:
                sens.add("reste")
                self.assertIn("Il reste", r4)
        self.assertEqual(sens, {"manque", "reste"})

    def test_p8_m07_comparaison_sans_division_decimale(self):
        for ex in (e for g in range(15) for e in tous_les_modeles(14000 + g) if e["id"] == "P8-M07"):
            r5 = ex["correction"].split("**Réponse 5")[1]
            n = ex["champs_reponse"][4]["attendu"]
            self.assertNotIn("quotient", r5.lower())
            self.assertIn(f"Avec {n} robinet", r5)
            self.assertIn(f"**{n} robinet", r5)

    def test_redaction_p8_m22_et_p8_m26(self):
        for ex in tous_les_modeles(15000):
            if ex["id"] == "P8-M22":
                self.assertNotIn("unités de conversion", ex["enonce"])
                self.assertRegex(ex["correction"], r"\d+ × \d{2} 000 ÷ 100 000")
            if ex["id"] == "P8-M26":
                self.assertIn("compare ta méthode avec la correction", ex["enonce"])
                self.assertNotIn("compare-les ensuite", ex["enonce"])

    def test_typographie_affichage_seulement(self):
        arbre = ast.parse(APP)
        code = next(ast.get_source_segment(APP, n) for n in arbre.body
                    if isinstance(n, ast.FunctionDef) and n.name == "_mc_typographie")
        espace = {"re": re}
        exec(code, espace)
        self.assertEqual(espace["_mc_typographie"]("Combien ? A : B ; C !"),
                         "Combien ? A : B ; C !")


if __name__ == "__main__":
    unittest.main()
