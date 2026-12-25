"""Lot 2 (1er décembre 2026) : annotations de compétences et historique.

- Chaque modèle actif du chapitre 1, tiré par le vrai sélecteur, reçoit un
  type de tâche pour chacune de ses questions, aussi via mathicap_adaptatif.
- Les 31 annotations historiques restent valables pour les anciens schémas.
- Un schéma ou un libellé inconnu ne reçoit aucune annotation inventée.
- L'historique rattache chaque modèle à son niveau réel, y compris les cinq
  modèles reclassés, et ne les répète plus d'une série à l'autre.
"""
import random
import unittest

import banque_priorites as banque
import mathicap_competences as mc
from mathicap_familles import MODELES_RETIRES
from mathicap_adaptatif import questions_pedagogiques
from mathicap_historique import (NIVEAU_REEL_MODELES_RECLASSES,
                                 id_modele_pour_niveau)

CAPACITE = {1: 26, 2: 24, 3: 33}
NB_QUESTIONS = {1: 4, 2: 5, 3: 5}
RECLASSES = {2: {"P9-M01", "P9-M13"}, 3: {"P8-M03", "P8-M05", "P8-M06"}}


def banque_complete(difficulte, graine):
    etat = random.getstate()
    try:
        random.seed(graine)
        return banque.generer_exercices_priorites(difficulte, CAPACITE[difficulte])
    finally:
        random.setstate(etat)


class TestAnnotationsCompetences(unittest.TestCase):
    def test_83_modeles_annotes_sur_tirages_reels(self):
        vus = set()
        for d in (1, 2, 3):
            for graine in range(40):
                for ex in banque_complete(d, 7000 + 100 * d + graine):
                    vus.add(ex["id"])
                    tags = mc.competences_par_question(ex)
                    with self.subTest(modele=ex["id"], graine=graine):
                        self.assertEqual(sorted(tags),
                                         list(range(1, NB_QUESTIONS[d] + 1)))
                        for valeurs in tags.values():
                            self.assertEqual(len(valeurs), 1)
                            self.assertIn(valeurs[0], mc.CATEGORIES.values())
        self.assertEqual(len(vus), 83)
        # Six doublons N9 annotés mais plus tirés depuis le 25/12/2026.
        self.assertEqual(vus | MODELES_RETIRES,
                         set(mc.ANNOTATIONS_BANQUE_20261201) | set(mc.ANNOTATIONS_N9_20261225))

    def test_bilan_adaptatif_recoit_les_types_de_tache(self):
        for d in (1, 2, 3):
            for ex in banque_complete(d, 8100 + d):
                evaluables = [c for c in ex["champs_reponse"]
                              if c.get("type") != "texte_libre"]
                questions, _, fiable = questions_pedagogiques(
                    ex, [True] * len(evaluables))
                with self.subTest(modele=ex["id"]):
                    self.assertTrue(fiable)
                    self.assertTrue(all(q["competences"] for q in questions))

    def test_registre_coherent(self):
        for ident, a in mc.ANNOTATIONS_BANQUE_20261201.items():
            codes = a["codes"].split()
            with self.subTest(modele=ident):
                self.assertEqual(len(codes), len(a["champs"]))
                self.assertEqual(len(codes), len(a["libelles"]))
                self.assertTrue(set(codes) <= set(mc.CATEGORIES))
                self.assertEqual([q for q, _, _ in a["champs"]],
                                 list(range(1, len(codes) + 1)))

    def test_annotations_historiques_inchangees(self):
        self.assertEqual(len(mc.CODES_PAR_MODELE), 31)
        # Exercice reconstitué selon l'ancien schéma de P7-M04.
        champs = [
            {"question": q, "id": i, "type": t, "libelle": lib[0]}
            for (q, i, t), lib in zip(mc.CHAMPS_PAR_MODELE["P7-M04"],
                                      mc.LIBELLES_ACCEPTES_PAR_MODELE["P7-M04"])
        ]
        tags = mc.competences_par_question({"id": "P7-M04", "champs_reponse": champs})
        self.assertEqual(tags, {1: ["Coûts et budgets"], 2: ["Coûts et budgets"],
                                3: ["Comparaisons et décisions"]})

    def test_aucune_annotation_inventee(self):
        ex = banque_complete(2, 8300)[0]
        self.assertTrue(mc.competences_par_question(ex))
        modifie = dict(ex, champs_reponse=[dict(c) for c in ex["champs_reponse"]])
        modifie["champs_reponse"][0]["libelle"] = "Libellé inconnu"
        self.assertEqual(mc.competences_par_question(modifie), {})
        self.assertEqual(mc.competences_par_question(dict(ex, id="P8-M99")), {})
        self.assertEqual(mc.competences_par_question(
            dict(ex, champs_reponse=ex["champs_reponse"][:-1])), {})


class TestHistoriqueNiveauReel(unittest.TestCase):
    def test_chaque_modele_rattache_a_son_niveau_reel(self):
        for d in (1, 2, 3):
            ids = {ex["id"] for ex in banque_complete(d, 9100 + d)}
            for ident in ids:
                with self.subTest(modele=ident, niveau=d + 6):
                    self.assertEqual(id_modele_pour_niveau(ident, d), ident)
                    for autre in {1, 2, 3} - {d}:
                        self.assertIsNone(id_modele_pour_niveau(ident, autre))

    def test_reclassements_coherents_avec_le_selecteur(self):
        for d, attendus in RECLASSES.items():
            ids = {ex["id"] for ex in banque_complete(d, 9200 + d)}
            self.assertTrue(attendus <= ids)
        self.assertEqual(set(NIVEAU_REEL_MODELES_RECLASSES),
                         RECLASSES[2] | RECLASSES[3])

    def test_anciens_alias_conserves(self):
        self.assertEqual(id_modele_pour_niveau("P7-01", 1), "P7-M06")
        self.assertEqual(id_modele_pour_niveau("P8-02", 2), "P8-M02")
        self.assertEqual(id_modele_pour_niveau("P9-04", 3), "P9-M04")
        # Un alias ne réintroduit pas un modèle reclassé à un autre niveau.
        self.assertIsNone(id_modele_pour_niveau("P8-03", 2))
        self.assertIsNone(id_modele_pour_niveau("P9-01", 3))
        self.assertIsNone(id_modele_pour_niveau(None, 1))
        self.assertIsNone(id_modele_pour_niveau("P7-M01", 4))

    def test_pas_de_repetition_evitable_des_reclasses(self):
        """Simulation de dix séries de cinq, historique construit comme app.py."""
        for d, reclasses in RECLASSES.items():
            etat = random.getstate()
            try:
                random.seed(4200 + d)
                historique, series = [], []
                for _ in range(10):
                    ids = [ex["id"] for ex in banque.generer_exercices_priorites(
                        d, 5, historique_modeles=historique)]
                    series.append(ids)
                    nouveaux = [id_modele_pour_niveau(i, d) for i in ids]
                    historique = [i for i in nouveaux if i] + historique
            finally:
                random.setstate(etat)
            for n in range(1, len(series)):
                recents = {i for s in series[max(0, n - 3):n] for i in s}
                with self.subTest(niveau=d + 6, serie=n + 1):
                    # 24 ou 26 modèles : 15 récents laissent assez d'inédits.
                    self.assertFalse(set(series[n]) & recents & reclasses)


if __name__ == "__main__":
    unittest.main()
