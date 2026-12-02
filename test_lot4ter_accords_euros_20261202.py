"""Lot 4 ter (2 décembre 2026) : euros entiers et accord après « 1 ».

1. Décision d'Amor : une valeur entière s'écrit sans « ,00 » (« 15 € »), même
   dans un calcul où apparaît un prix avec centimes ; une valeur non entière
   garde deux décimales (« 0,60 € », « 12,90 € »).
2. « 1 fanions » → « 1 fanion », « 1 énigmes difficiles » → « 1 énigme
   difficile » ; les noms invariables (colis, fois, châssis) ne changent pas.
"""
import random
import re
import unittest

import banque_priorites as banque
from mathicap_accord import _NOMS, accorder_un
from mathicap_format import sans_zeros_inutiles

CAPACITE = {1: 26, 2: 24, 3: 26}


def tous_les_modeles(graine):
    etat = random.getstate()
    try:
        random.seed(graine)
        for d, cap in CAPACITE.items():
            yield from banque.generer_exercices_priorites(d, cap)
    finally:
        random.setstate(etat)


def textes(ex):
    yield "enonce", ex["enonce"]
    yield "correction", ex["correction"]
    for c in ex["champs_reponse"]:
        yield "libelle", c["libelle"]


class TestEurosEntiers(unittest.TestCase):
    def test_fonction(self):
        cas = [("16 × 1,00 = 16,00 €", "16 × 1 = 16 €"), ("0,60 €", "0,60 €"),
               ("12,90 €", "12,90 €"), ("1 200,00 €", "1 200 €"),
               ("3,005 kg", "3,005 kg"), ("0,00 €", "0 €"), ("2,0 km", "2 km"),
               ("16,0 km", "16 km"), ("208,0 L", "208 L"), ("2,05 km", "2,05 km"),
               ("0,5 km", "0,5 km")]
        for avant, apres in cas:
            with self.subTest(avant=avant):
                self.assertEqual(sans_zeros_inutiles(avant), apres)

    def test_aucune_valeur_entiere_en_00(self):
        """Ni « 15,00 € » ni « 2,0 km » (complété le 2/12/2026, séries N8)."""
        motif = re.compile(r"(?<![\d,])\d+,0+(?![\d])")
        for graine in range(40):
            for ex in tous_les_modeles(31000 + graine):
                for partie, texte in textes(ex):
                    with self.subTest(modele=ex["id"], partie=partie):
                        self.assertNotRegex(texte, motif)

    def test_centimes_toujours_a_deux_decimales(self):
        """Montant non entier : deux décimales (« 0,60 € », jamais « 0,6 € »)."""
        motif = re.compile(r"(?<![\d,])\d+,\d(?!\d)\s*€")
        for graine in range(40):
            for ex in tous_les_modeles(32000 + graine):
                for partie, texte in textes(ex):
                    with self.subTest(modele=ex["id"], partie=partie):
                        self.assertNotRegex(texte, motif)

    def test_p7_m04_photos(self):
        for graine in range(60):
            ex = next(e for e in tous_les_modeles(33000 + graine) if e["id"] == "P7-M04")
            self.assertNotIn(",00", ex["enonce"] + ex["correction"])


class TestAccordApresUn(unittest.TestCase):
    def test_fonction(self):
        cas = [("on réalise 1 fanions.", "on réalise 1 fanion."),
               ("- 1 énigmes difficiles ;", "- 1 énigme difficile ;"),
               ("= **1 batteries**", "= **1 batterie**"),
               ("16 − 15 = 1 moteurs manquants.", "16 − 15 = 1 moteur manquant."),
               ("4 nécessaires, 1 disponibles.", "4 nécessaires, 1 disponible."),
               ("reçoit 1 cristaux.", "reçoit 1 cristal."),
               ("1 nouvelles photographies seront ajoutées.",
                "1 nouvelle photographie sera ajoutée."),
               ("2 colis A et 1 colis B", "2 colis A et 1 colis B"),
               ("1 fois entièrement", "1 fois entièrement"),
               ("11 fanions", "11 fanions"), ("2 001 fanions", "2 001 fanions"),
               ("0,1 points", "0,1 points"), ("21 fanions", "21 fanions")]
        for avant, apres in cas:
            with self.subTest(avant=avant):
                self.assertEqual(accorder_un(avant), apres)

    def test_aucun_pluriel_apres_un_dans_la_banque(self):
        pluriels = "|".join(sorted(map(re.escape, _NOMS), key=len, reverse=True))
        motif = re.compile(rf"(?<![\d,.])(?<!\d[  ])\b1[  ]+(?:\*\*)?(?:{pluriels})\b")
        for graine in range(60):
            for ex in tous_les_modeles(34000 + graine):
                for partie, texte in textes(ex):
                    with self.subTest(modele=ex["id"], partie=partie):
                        self.assertNotRegex(texte, motif)

    def test_exercice_similaire_meme_finition(self):
        """Un générateur appelé directement (exercice similaire) est aussi accordé."""
        for graine in range(200):
            random.seed(35000 + graine)
            ex = banque.generer_modele_p7_couture()
            self.assertNotRegex(ex["correction"], r"(?<![\d\u00a0])1 fanions")
            random.seed(35000 + graine)
            ex = banque.generer_modele_p7_photos()
            self.assertNotIn(",00", ex["enonce"] + ex["correction"])


if __name__ == "__main__":
    unittest.main()
