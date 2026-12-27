"""Évaluation chronométrée du chapitre 1 (règles validées par Amor le 27/12/2026)."""
import collections
import json
import pathlib
import random
import re
import unittest
from datetime import datetime, timedelta, timezone

import mathicap_evaluation as ev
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
        self.assertEqual(ev.compter_restes(self.exercices, self.reponses), (1, 1))

    def test_sans_aucune_reponse(self):
        self.assertEqual(
            ev.bilan(self.exercices, ev.nouvelles_reponses(DEBUT))["note"], 0)

    def test_temps_fixe_par_le_serveur(self):
        r = ev.nouvelles_reponses(DEBUT)
        self.assertEqual(ev.secondes_restantes(r, DEBUT + timedelta(minutes=10)), 1200)
        self.assertLess(ev.secondes_restantes(r, DEBUT + timedelta(minutes=31)), 0)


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
        self.assertEqual(page.count(".update("), 1)

    def test_page_branchee(self):
        accueil = (RACINE / "mathicap_accueil.py").read_text(encoding="utf-8")
        self.assertIn('"Évaluations": "evaluations"', accueil)
        self.assertIn('"evaluations": "Évaluations"', (RACINE / "app.py").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
