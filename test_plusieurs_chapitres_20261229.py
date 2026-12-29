"""Lot technique « plusieurs chapitres » (29/12/2026) : un faux chapitre 2,
à l'essai, passe partout sans rien changer au chapitre 1."""
import ast
import pathlib
import random
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

import mathicap_chapitres as c
import mathicap_defi as d
import mathicap_evaluation as ev
import mathicap_melange as m
import mathicap_problemes as pb
from mathicap_adaptatif import analyser_bilan, conseil_argumente, notions_attendues
from mathicap_diagnostic import premier_bilan
from mathicap_historique import dernier_niveau
from mathicap_saisie import INVALIDE, analyser_saisie, groupes_questions, statuts_champs
from mathicap_tableau_bilan import (CLE_PREMIERES_REPONSES, avant_correction_admis,
                                    calculer_bilan, lignes_par_notion)
from test_qcm_lot1_20261227 import AvecQCM

RACINE = pathlib.Path(__file__).resolve().parent
APP = (RACINE / "app.py").read_text(encoding="utf-8")
CH1, CH2 = c.CHAPITRE_1, "2. Nombres relatifs"
ELEVES = "https://mon-prof-de-maths.streamlit.app/"
ESSAI = "https://mathicap-test-pr2.streamlit.app/"
PARTIES = ("Les nombres relatifs", "Repérage sur une droite graduée",
           "Repérage dans un repère orthogonal du plan", "Comparaison de nombres relatifs")
COMPETENCES = {n: {f"R{n}-C{i}": {"libelle": f"Compétence {i}", "partie": PARTIES[i % 4]}
                   for i in range(10)} for n in (1, 2)}


def exercice(partie, code=None):
    """4 questions de réponses négatives ou au choix."""
    lignes, corrections, champs = [], [], []
    for q in range(1, 5):
        a = random.randint(2, 9999)
        lignes.append(f"{q}. Quel est l'opposé de {a} ? ({partie})")
        corrections.append(f"{q}. −{a}")
        choix = q == 4
        champs.append({"id": f"calcul_{q}", "question": q, "libelle": f"Résultat du calcul {q}",
                       "type": "choix" if choix else "nombre",
                       "attendu": f"−{a}" if choix else -a,
                       **({"options": [f"−{a}", str(a)]} if choix else {}),
                       **({"competence": code} if code else {})})
    return {"id": "X", "enonce": "Réponds :\n\n" + "\n\n".join(lignes),
            "correction": "\n\n".join(corrections), "reponse_attendue": None,
            "champs_reponse": champs, "mathicap_gabarits": ["X"]}


FAUX = c.Chapitre(
    nom=CH2, parties=PARTIES, competences=COMPETENCES,
    generer_competence=lambda n, code, sac: exercice(COMPETENCES[n][code]["partie"], code),
    generer=lambda partie, niveau, sac: exercice(partie),
    cours=dict(zip(PARTIES, ("relatifs", "droite", "repere", "comparer"))),
    melange_qcm="melange_2", mot_competence="compétence", niveaux=(1, 2, 3, 4, 5, 6),
    evaluation=c.PlanEvaluation(calculs=tuple((p, (2, 3, 4)) for p in PARTIES)),
    a_l_essai=True)


class AvecChapitre2(unittest.TestCase):
    def setUp(self):
        random.seed(29)
        ajout = mock.patch.dict(c.CHAPITRES, {CH2: FAUX})
        ajout.start()
        self.addCleanup(ajout.stop)


def saisies(ex, fausses=()):
    return {ch["id"]: ("" if ch["question"] in fausses and ch["type"] == "choix"
                       else "12345678" if ch["question"] in fausses
                       else str(ch["attendu"]).replace(".", ","))
            for ch in ex["champs_reponse"]}


def ligne(code, exercices, reponses, jour):
    date = f"2026-12-{jour:02d}T10:00:00+00:00"
    evenements = []
    for i, (ex, s) in enumerate(zip(exercices, reponses), 1):
        b = premier_bilan(ex, {"champs": s})
        evenements.append({"code_reprise": code, "numero_exercice": i, "evenement": "verification",
                           "complet": b["complet"], "bonnes": b["bonnes"], "total": b["total"],
                           "reponses_evaluables": b["reponses"], "enregistre_le": date})
    return {"id": code, "code_reprise": code, "exercices": exercices, "created_at": date,
            "reponses": {CLE_PREMIERES_REPONSES: {
                str(i): {"champs": s} for i, s in enumerate(reponses, 1)}}}, evenements


class TestFiches(AvecChapitre2):
    def test_a_l_essai_seulement_dans_l_application_de_test(self):
        self.assertEqual(c.chapitres_ouverts(ELEVES), (CH1,))
        self.assertEqual(c.chapitres_ouverts(None), (CH1,))
        self.assertEqual(c.chapitres_ouverts(ESSAI), (CH1, CH2))

    def test_fiches_conformes_au_catalogue_et_codes_uniques(self):
        catalogue = next(ast.literal_eval(n.value) for n in ast.parse(APP).body
                         if isinstance(n, ast.Assign) and n.targets[0].id == "CHAPITRES_MATHICAP")
        vus = set()
        for nom, fiche in c.CHAPITRES.items():
            self.assertEqual(nom, fiche.nom)
            self.assertEqual(list(fiche.parties), catalogue[nom])
            self.assertEqual(set(fiche.cours), set(fiche.parties))
            for repertoire in fiche.competences.values():
                self.assertFalse(vus & set(repertoire))
                vus |= set(repertoire)
                self.assertTrue({f["partie"] for f in repertoire.values()} <= set(fiche.parties))

    def test_plus_aucun_chapitre_ecrit_en_dur_dans_les_modules(self):
        for fichier in ("defi", "melange", "adaptatif", "problemes", "tableau_bilan",
                        "evaluation", "evaluation_page", "fiches", "cours_qcm"):
            source = (RACINE / f"mathicap_{fichier}.py").read_text(encoding="utf-8")
            self.assertNotIn('"1. Opérations"', source, fichier)


class TestSeriesEtDefis(AvecChapitre2):
    def test_series_defis_et_cibles_du_chapitre_2(self):
        for niveau in range(1, 6):
            noms = [n for n, _ in m.notions_du_niveau(niveau, CH2)]
            self.assertEqual(noms, notions_attendues(CH2, niveau))
            serie = m.generer_serie(niveau, 5, chapitre=CH2)
            defi = d.composer_defi(niveau, chapitre=CH2)
            cibles = m.exercices_cibles(niveau, noms[:2], 3, chapitre=CH2)
            entrainement = d.entrainement_sur(niveau, noms[:3], score=(5, 10), chapitre=CH2)
            self.assertEqual([len(serie), len(cibles), len(entrainement)], [5, 3, 3])
            for ex in [*serie, defi, *cibles, *entrainement]:
                self.assertEqual((ex["mathicap_chapitre"], ex["mathicap_niveau"]), (CH2, niveau))
                self.assertTrue(avant_correction_admis(ex))
                self.assertTrue(set(d.notions_des_questions(ex)) <= set(noms))
            self.assertEqual(len(groupes_questions(defi["champs_reponse"])),
                             d.questions_du_defi(niveau, CH2)[0])
            self.assertEqual(m.exercices_cibles(niveau, noms[:2], 3), [])

    def test_nombres_affiches_pour_le_defi(self):
        self.assertEqual([d.questions_du_defi(n) for n in range(1, 6)],
                         [(10, 8), (11, 9), (10, 8), (10, 8), (10, 8)])
        self.assertEqual(d.questions_du_defi(3, CH2), (8, 7))

    def test_defis_separes_par_chapitre(self):
        defi1, defi2 = d.composer_defi(1), d.composer_defi(1, chapitre=CH2)
        reussi, _ = ligne("A", [defi1], [saisies(defi1)], 10)
        rate, _ = ligne("B", [defi2], [saisies(defi2, fausses=(1, 2, 3))], 11)
        suivi = d.suivi_par_chapitre(d.historiques([reussi, rate]), "2026-12-11")
        self.assertTrue(suivi[CH1]["etats"][1]["dernier"]["reussi"])
        self.assertFalse(suivi[CH2]["etats"][1]["dernier"]["reussi"])
        self.assertEqual(suivi[CH2]["etats"][1]["echecs"], 1)

    def test_tour_de_role_n6_par_chapitre(self):
        ex = dict(exercice(PARTIES[0]), mathicap_chapitre=CH2, mathicap_niveau=6,
                  mathicap_partie=PARTIES[0])
        serie = [{"exercices": [ex], "reponses": {"1": {"champs": saisies(ex)}}}]
        ordre = pb.notions_a_tour_de_role(serie, PARTIES, 4, random.shuffle, CH2)
        self.assertEqual(ordre[-1], PARTIES[0])
        self.assertIn("les 4 notions du chapitre", pb.explication_page(6, CH2))
        self.assertIn("les 5 notions du chapitre", pb.explication_page(6))


class TestConseil(AvecChapitre2):
    def test_bilan_et_conseil_par_chapitre(self):
        s1 = m.generer_serie(1, 5)
        s2 = m.generer_serie(1, 5, chapitre=CH2)
        l1, e1 = ligne("A", s1, [saisies(x) for x in s1], 10)
        l2, e2 = ligne("B", s2, [saisies(x, fausses=(1, 2, 3)) for x in s2], 11)
        points = calculer_bilan([{"serie": l1, "numero": 1}, {"serie": l2, "numero": 2}],
                                e1 + e2)["points"]
        g1, g2 = analyser_bilan(points)
        self.assertEqual((g1["chapitre"], g1["statut"]), (CH1, "encourageant"))
        self.assertEqual((g2["chapitre"], g2["statut"]), (CH2, "a_consolider"))
        self.assertEqual(len(lignes_par_notion(g2["stats"]["competences"], CH2, 1)), 10)
        self.assertEqual(g2["cible"]["chapitre"], CH2)
        self.assertIn("Compétence", conseil_argumente(g2)[2])

    def test_mot_du_chapitre_quand_il_reste_des_notions(self):
        for chapitre, mot in ((CH1, "Chaque opération"), (CH2, "Chaque compétence")):
            noms = [n for n, _ in m.notions_du_niveau(1, chapitre)][:4]
            exs = [m.exercice_sur(1, noms, chapitre=chapitre) for _ in range(5)]
            for x in exs:
                x["mathicap_chapitre"], x["mathicap_niveau"] = chapitre, 1
            l, e = ligne("A", exs, [saisies(x) for x in exs], 10)
            g = analyser_bilan(calculer_bilan([{"serie": l, "numero": 1}], e)["points"])[0]
            self.assertEqual(g["statut"], "a_completer")
            self.assertIn(mot, conseil_argumente(g)[2])

    def test_niveau_de_depart_du_chapitre(self):
        series = [{"exercices": [{"mathicap_chapitre": CH1, "mathicap_niveau": 5}]},
                  {"exercices": [{"mathicap_chapitre": CH2, "mathicap_niveau": 2}]}]
        self.assertEqual([dernier_niveau(series, x) for x in (CH1, CH2, "3. X")], [5, 2, None])


class TestEvaluation(AvecChapitre2):
    def test_tirage_et_une_par_jour_et_par_chapitre(self):
        exercices = ev.composer(chapitre=CH2)
        questions = ev.questions(exercices)
        self.assertEqual(len(questions), 20)
        self.assertEqual({q["partie"] for q in questions[:12]}, set(PARTIES))
        maintenant = datetime(2026, 12, 29, 15, tzinfo=timezone.utc)
        faite = ev.nouvelles_reponses(maintenant, CH2)
        plus_tard = maintenant + timedelta(hours=1)
        self.assertFalse(ev.essai_disponible([faite], plus_tard, CH2))
        self.assertTrue(ev.essai_disponible([faite], plus_tard, CH1))
        del faite[ev.MARQUEUR]["chapitre"]  # évaluation d'avant ce lot
        self.assertEqual(ev.chapitre_de(faite), CH1)
        self.assertFalse(ev.essai_disponible([faite], plus_tard))

    def test_note_avec_nombres_negatifs_et_choix(self):
        exercices = ev.composer(chapitre=CH2)
        reponses = {**ev.nouvelles_reponses(chapitre=CH2),
                    **{str(i): saisies(x) for i, x in enumerate(exercices, 1)}}
        bilan = ev.bilan(exercices, reponses)
        self.assertEqual((bilan["note"], bilan["total"]), (20, 20))


class TestCoursEtQCM(AvecQCM):
    def setUp(self):
        super().setUp()
        ajout = mock.patch.dict(c.CHAPITRES, {CH2: FAUX})
        ajout.start()
        self.addCleanup(ajout.stop)

    def test_notions_du_chapitre(self):
        self.assertEqual(self.qcm._notion_suivante("distributivite"), None)
        self.assertEqual(self.qcm._notion_suivante("relatifs"), "droite")
        self.assertEqual(c.chapitre_du_cours("melange_2"), CH2)
        self.assertTrue(self.qcm._est_melange("melange"))

    def test_qcm_de_chapitre_dix_questions_pour_quatre_notions(self):
        banque = {n: [{"id": f"{n}{i}", "question": f"Question {'x' * i} {n} ?",
                       "options": ["a", "b", "c", "d"], "answer": 0, "explain": "."}
                      for i in range(12)] for n in FAUX.cours.values()}
        with mock.patch.dict(self.qcm.QUESTION_BANK, banque):
            tirage = self.qcm._tirer_questions("melange_2")
        self.assertEqual(len({q["id"] for q in tirage}), 10)
        compte = sorted(sum(q["id"].startswith(n) for q in tirage) for n in FAUX.cours.values())
        self.assertEqual(compte, [2, 2, 3, 3])


class TestSaisieDesRelatifs(unittest.TestCase):
    def test_ecritures_acceptees(self):
        for texte, valeur in (("(-4)", -4), ("(−4)", -4), ("–4", -4), ("( - 4,5 )", -4.5),
                              ("(+3)", 3), ("-1 500", -1500), ("(-1 500)", -1500)):
            self.assertEqual(analyser_saisie(texte)[:2], ("valide", valeur), texte)
        self.assertEqual(analyser_saisie("(−4) °C", "°C")[:2], ("valide", -4))

    def test_ecritures_toujours_refusees(self):
        for texte in ("(4)", "(-4", "-4)", "3(-4)", "(-4)(-5)", "4–3", "–", "(-1.000)", "()"):
            champ = {"id": "a", "type": "nombre", "attendu": -4}
            self.assertEqual(statuts_champs([champ], {"a": texte})[0][1], INVALIDE, texte)


if __name__ == "__main__":
    unittest.main()
