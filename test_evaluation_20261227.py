"""Évaluation chronométrée du chapitre 1 (règles validées par Amor le 27/12/2026)."""
import collections
import json
import pathlib
import random
import re
import unittest
from datetime import datetime, timedelta, timezone

import banque_n1_n6 as banque
import mathicap_evaluation as ev
from banque_n1_n6_enrichissement import div_n6_p5
from mathicap_saisie import groupes_questions

RACINE = pathlib.Path(__file__).resolve().parent
DEBUT = datetime(2026, 12, 27, 20, 0, tzinfo=timezone.utc)


def juste(champ):
    return str(champ["attendu"]).replace(".", ",")


def tout_juste(exercices):
    return {str(i): {c["id"]: juste(c) for c in ex["champs_reponse"]}
            for i, ex in enumerate(exercices, 1)}


class TestTirage(unittest.TestCase):
    def test_vingt_questions_completes(self):
        random.seed(27)
        for _ in range(60):
            exercices = json.loads(json.dumps(ev.composer()))
            qs = ev.questions(exercices)
            self.assertEqual([q["numero"] for q in qs], list(range(1, 21)))
            for q in qs:
                self.assertTrue(q["enonce"] and q["correction"], q)
                self.assertEqual(len(groupes_questions(q["champs"])), 1, q)
                self.assertGreaterEqual(min(c["attendu"] for c in q["champs"]), 0)
            comptes = collections.Counter(q["partie"] for q in qs)
            self.assertEqual(comptes, {ev.DECIMAUX: 3, ev.EUCLIDIENNE: 2, ev.DIVISION: 2,
                                       ev.PRIORITES: 3, ev.DISTRIBUTIVITE: 2, ev.PROBLEMES: 8})
            self.assertEqual(sum(bool(q["contexte"]) for q in qs), 2)
            self.assertNotEqual(exercices[1]["mathicap_gabarits"], exercices[2]["mathicap_gabarits"])

    def test_nouvelles_questions_a_chaque_evaluation(self):
        random.seed(5)
        vues = set()
        for _ in range(6):
            textes = {q["enonce"] for q in ev.questions(ev.composer(vues))[:12]}
            self.assertFalse(textes & vues)
            vues |= textes


class TestNote(unittest.TestCase):
    def setUp(self):
        random.seed(3)
        self.exercices = ev.composer()
        self.reponses = {**ev.nouvelles_reponses(DEBUT), **tout_juste(self.exercices)}

    def note(self, minutes=12):
        return ev.bilan(self.exercices, self.reponses, DEBUT + timedelta(minutes=minutes))

    def test_note_et_temps(self):
        b = self.note()
        self.assertEqual((b["note"], b["total"], b["secondes"]), (20, 20, 720))
        self.assertEqual(sum(t for _, _, t in b["par_partie"]), 20)
        self.assertEqual(self.note(90)["secondes"], 1800)

    def test_case_vide_fausse_ou_illisible_compte_zero(self):
        for i, valeur in enumerate(("", "999999", "abc"), 1):
            self.reponses["1"][self.exercices[0]["champs_reponse"][i * 3 - 3]["id"]] = valeur
        self.assertEqual(self.note()["note"], 17)
        vides, illisibles = ev.questions_a_signaler(self.exercices, self.reponses)
        self.assertEqual((len(vides), len(illisibles)), (1, 1))

    def test_sans_aucune_reponse(self):
        self.assertEqual(
            ev.bilan(self.exercices, ev.nouvelles_reponses(DEBUT))["note"], 0)

    def test_temps_fixe_par_le_serveur(self):
        r = ev.nouvelles_reponses(DEBUT)
        self.assertEqual(ev.secondes_restantes(r, DEBUT + timedelta(minutes=10)), 1200)
        self.assertLess(ev.secondes_restantes(r, DEBUT + timedelta(minutes=31)), 0)


class TestLimiteEtSuppression(unittest.TestCase):
    APRES_MIDI = ev.LIMITE_DEPUIS + timedelta(days=3)

    def rendue(self, debut):
        return {**ev.nouvelles_reponses(debut), "1": {"calcul_1": "5"}, ev.RENDUE: {"note": 3}}

    def test_une_par_jour_heure_de_paris(self):
        essai = self.rendue(self.APRES_MIDI)
        self.assertTrue(ev.essai_disponible([], self.APRES_MIDI))
        self.assertFalse(ev.essai_disponible([essai], self.APRES_MIDI + timedelta(hours=2)))
        # 16 h 30 à Paris (hiver) : minuit est 7 h 30 plus tard.
        self.assertFalse(ev.essai_disponible([essai], self.APRES_MIDI + timedelta(hours=7, minutes=29)))
        self.assertTrue(ev.essai_disponible([essai], self.APRES_MIDI + timedelta(hours=7, minutes=30)))

    def test_supprimer_ne_rend_pas_d_essai_et_ne_garde_rien(self):
        trace = ev.trace_supprimee(self.rendue(self.APRES_MIDI))
        self.assertTrue(ev.est_supprimee(trace))
        self.assertEqual(set(trace), {ev.MARQUEUR, ev.RENDUE})
        self.assertNotIn("note", trace[ev.RENDUE])
        self.assertFalse(ev.essai_disponible([trace], self.APRES_MIDI))
        self.assertTrue(ev.essai_disponible([trace], self.APRES_MIDI + timedelta(days=1)))
        self.assertFalse(ev.est_supprimee(self.rendue(self.APRES_MIDI)))
        self.assertFalse(ev.est_supprimee(ev.nouvelles_reponses(self.APRES_MIDI)))


class TestProblemesSansReponseDonnee(unittest.TestCase):
    """Retour d'Amor du 28/12 : un sac de 4 kg, puis « Lina achète 4 kg »."""

    def test_marche(self):
        for _ in range(600):
            enonce, _, _ = banque.div_n6_p3()
            sac = re.search(r"un sac de ([\d,]+) kg", enonce)[1]
            self.assertNotEqual(sac, re.search(r"achète ([\d,]+) kg", enonce)[1])

    def test_velo(self):
        for _ in range(600):
            enonce, _, _ = div_n6_p5()
            trajet = re.search(r"parcourt ([\d,]+) km", enonce)[1]
            self.assertNotIn(f"pour parcourir {trajet} km", enonce)


class TestSeparationDesSeries(unittest.TestCase):
    """Aucune lecture des séries ne doit prendre une évaluation pour une série."""

    def test_toutes_les_lectures_excluent_les_evaluations(self):
        source = (RACINE / "app.py").read_text(encoding="utf-8")
        verifiees = 0
        for m in re.finditer(r'table\("series_exercices"\)', source):
            requete = source[m.end():m.end() + 900]
            fin = requete.find(".execute()")
            requete = requete[:fin if fin >= 0 else None]
            # Une série précise, retrouvée par son code, n'est pas une liste.
            if re.search(r"\.(insert|update)\(", requete):
                continue
            verifiees += 1
            self.assertIn('.is_(_MC_SANS_EVALUATION, "null")', requete)
        self.assertGreaterEqual(verifiees, 15)

    def test_une_evaluation_rendue_est_figee(self):
        page = (RACINE / "mathicap_evaluation_page.py").read_text(encoding="utf-8")
        ecriture = page[page.index("def _ecrire"):page.index("def _rendre")]
        self.assertIn('.is_(ev.NON_RENDUE, "null")', ecriture)
        # Seule autre écriture : la suppression, qui vide l'évaluation rendue.
        self.assertEqual(page.count(".update({"), 2)
        self.assertIn('"reponses": ev.trace_supprimee(', page)

    def test_sans_limite_seulement_sur_l_application_de_test(self):
        import ast
        from types import SimpleNamespace as NS
        from urllib.parse import urlsplit
        page = (RACINE / "mathicap_evaluation_page.py").read_text(encoding="utf-8")
        fonctions = [n for n in ast.parse(page).body if isinstance(n, ast.FunctionDef)
                     and n.name == "_application_de_test"]
        adresse = re.search(r'HOTE_DE_TEST = "(.+)"', page)[1]
        for url, attendu in (("https://mathicap-test-pr2.streamlit.app/", True),
                             ("https://mon-prof-de-maths.streamlit.app/?x=mathicap-test", False),
                             (None, False)):
            espace = {"st": NS(context=NS(url=url)), "urlsplit": urlsplit, "HOTE_DE_TEST": adresse}
            exec(compile(ast.Module(fonctions, []), "page", "exec"), espace)
            self.assertEqual(espace["_application_de_test"](), attendu, url)

    def test_page_branchee(self):
        accueil = (RACINE / "mathicap_accueil.py").read_text(encoding="utf-8")
        self.assertIn('"Évaluations": "evaluations"', accueil)
        self.assertIn('"evaluations": "Évaluations"', (RACINE / "app.py").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
