"""Rééquilibrage du N9 (plan validé par Amor le 25/12/2026).

Les réponses des 13 nouveaux problèmes sont recalculées depuis le TEXTE de
l'énoncé, par simulation ou recherche exhaustive : aucune formule du
générateur n'est reprise.
"""
import collections
import random
import re
import unittest

import banque_n9_varies as varies
import banque_priorites as banque
from mathicap_competences import competences_par_question
from mathicap_familles import FAMILLES, MODELES_RETIRES, choisir_varie, famille
from mathicap_problemes import ETAPE_FINALE, modeles_cibles
from mathicap_questions_en_ligne import plan_questions_en_ligne
from mathicap_saisie import analyser_saisie
from mathicap_unites import unite_connue

TIRAGES = 200
NOUVEAUX = tuple(f"P9-M{i}" for i in range(26, 39))


def generer(modele, graine):
    return getattr(banque, f"generer_modele_p9_m{modele[-2:]}")(seed=graine)


def nombres(texte):
    texte = re.sub(r"(?<=\d)\s(?=\d{3}\b)", "", texte)
    return [float(x.replace(",", ".")) if "," in x else int(x)
            for x in re.findall(r"\d+(?:,\d+)?", texte)]


def minutes(texte):
    m = re.search(r"(\d+) h(?:eures?)?(?: (\d+))?(?!\w)", texte)
    return int(m[1]) * 60 + int(m[2] or 0)


def parties(ex):
    """Nombres de l'introduction, de chaque question et du nouveau défi."""
    intro, suite = ex["enonce"].split("**Questions**")
    questions = [nombres(q) for q in re.findall(r"(?m)^\d\. (.*)$", suite)]
    defi = re.search(r"\*\*Nouveau défi :\*\* (.*)", suite)[1]
    return intro, questions, defi


def o_bassin(intro, q, defi):
    plein, depart, pompe, fuite = nombres(intro)
    _, avant, arret = nombres(defi)

    def remplir(panne):
        eau, t = depart, 0
        while eau < plein:
            t += 1
            eau += (0 if panne and avant < t <= avant + arret else pompe) - fuite
        assert eau == plein
        return t
    t = remplir(False)
    return [plein - depart, pompe - fuite, t, sum(fuite for _ in range(t)), remplir(True)]


def o_velo(intro, q, defi):
    distance, lina, sami = nombres(intro)
    retard = nombres(defi)[0]

    def rencontre(decalage):
        t = x = y = 0
        while x + y < distance:
            t += 1
            x += lina
            y += sami if t > decalage else 0
        assert x + y == distance
        return t, x
    t, x = rencontre(0)
    apres = q[1][0]
    return [lina + sami, distance - lina * apres - sami * apres, t, x, rencontre(retard)[0]]


def o_musee(intro, q, defi):
    groupes, eleves, ecart, visite = nombres(intro)
    groupes2, limite = nombres(defi)[0], minutes(defi)
    entrees = [i * ecart for i in range(groupes)]
    presents = max(sum(e <= t < e + visite for e in entrees) for t in range(entrees[-1] + 1))
    ecart2 = max(e for e in range(1, 200) if (groupes2 - 1) * e + visite <= limite)
    return [entrees[-1], entrees[-1] + visite, presents, presents * eleves, ecart2]


def o_impression(intro, q, defi):
    journaux, pages, ancienne, nouvelle = nombres(intro)
    panne = nombres(defi)[0]

    def duree(jusqua):
        fait = t = a = b = 0
        while fait < journaux * pages:
            t += 1
            a += ancienne
            b += nouvelle if t <= jusqua else 0
            fait = a + b
        assert fait == journaux * pages
        return t, b - a
    t, plus = duree(10**6)
    return [journaux * pages, duree(0)[0], t, plus, duree(panne)[0]]


def o_gare(intro, q, defi):
    debut, bus, tram, h1, h2, *_ = nombres(intro)
    navette = nombres(defi)[1]
    assert debut == h1
    b, t, s = ({m for m in range((h2 - h1) * 60 + 1) if m % p == 0} for p in (bus, tram, navette))
    return [min((b & t) - {0}), len(b), len(t), len(b & t), len(b & t & s)]


def o_defile(intro, q, defi):
    a, b = nombres(intro)
    reste = q[1][1]
    bas, haut = q[2][0], q[2][1]
    ajout, maximum = nombres(defi)
    def ok(x, r):
        return x % a == r and x % b == r
    total, = [x for x in range(bas, haut + 1) if ok(x, reste)]
    rangees = min(k for k in range(1, 400) if (total + ajout) % k == 0 and (total + ajout) // k <= maximum)
    return [min(x for x in range(1, 500) if ok(x, 0)), min(x for x in range(b + 1, 500) if ok(x, reste)),
            total, len(range(a, total + 1, a)), rangees]


def o_sachets(intro, q, defi):
    stylos, carnets = nombres(intro)
    badges = nombres(defi)[0]
    k = q[0][0]
    def maxi(*xs):
        return max(d for d in range(1, 500) if all(x % d == 0 for x in xs))
    assert stylos % k == carnets % k == 0
    m, m3 = maxi(stylos, carnets), maxi(stylos, carnets, badges)
    return [(stylos + carnets) / k, m, carnets / m, (stylos + carnets) / m, (stylos + carnets + badges) / m3]


def o_sol(intro, q, defi):
    longueur, largeur = nombres(intro)
    petit, prix, longueur2 = q[0][0], q[3][0], nombres(defi)[0]
    def grand(l):
        return max(d for d in range(1, 1000) if l % d == 0 and largeur % d == 0)
    def dalles(l, c):
        assert l % c == 0 == largeur % c
        return l * largeur / c ** 2
    c = grand(longueur)
    return [dalles(longueur, petit), c, dalles(longueur, c), dalles(longueur, c) * prix,
            dalles(longueur2, grand(longueur2))]


def o_gateaux(intro, q, defi):
    oeufs, farine, sucre, so, sf, ss = nombres(intro)
    parts, par = nombres(defi)
    sf, ss = round(sf * 1000), round(ss * 1000)
    def combien(stock, besoin):
        k = 0
        while (k + 1) * besoin <= stock:
            k += 1
        return k
    trois = combien(so, oeufs), combien(sf, farine), combien(ss, sucre)
    gateaux = next(k for k in range(1, 200) if k * par >= parts)
    return [*trois, ss - min(trois) * sucre, gateaux * farine - sf]


def o_bijoux(intro, q, defi):
    cp, cf, bp, bf, perles, metres, colliers = nombres(intro)
    fil = round(metres * 100)
    avant, moins = nombres(defi)
    assert avant == colliers
    def bracelets(nb):
        return max(k for k in range(200) if nb * cp + k * bp <= perles and nb * cf + k * bf <= fil)
    k = bracelets(colliers)
    return [colliers * cp, fil - colliers * cf, k, perles - colliers * cp - k * bp, bracelets(moins)]


def o_lanternes(intro, q, defi):
    recette, equipe = [p for p in intro.split("\n\n") if p.strip()][1:3]
    feuilles, duree = nombres(recette)
    eleves = nombres(equipe)[0]
    temps = minutes(equipe)
    pochettes, par, dechirees, boites, bougies = nombres(equipe.split(". ", 1)[1])
    cible = nombres(defi)[0]
    assert minutes(defi) == temps
    utilisables = pochettes * par - dechirees
    fait = max(k for k in range(300) if k * feuilles <= utilisables and k <= boites * bougies
               and k * duree <= eleves * temps)
    plus = next(k for k in range(50) if (eleves + k) * (temps // duree) >= cible)
    return [utilisables, eleves * temps, fait, utilisables - fait * feuilles, plus]


def o_librairie(intro, q, defi):
    livraison, vendus, reste = nombres(intro)
    vraie, fausse, meme, rendus = nombres(defi)
    assert (fausse, meme) == (livraison, reste)
    depart, = [s for s in range(0, 1000, 2) if s - s // 2 + livraison - vendus == reste]
    vrai, = [s for s in range(0, 1000, 2) if s - s // 2 + vraie - vendus + rendus == reste]
    return [reste + vendus, depart // 2, depart, depart // 2 + vendus, vrai]


def o_pommes(intro, q, defi):
    mots = {"le double": 2, "le triple": 3, "le quadruple": 4}
    def fois(texte):
        f, = [v for m, v in mots.items() if m in texte]
        return f
    total, plus = nombres(intro)
    total2, moins = nombres(defi)
    r, = [x for x in range(500) if x + x + plus + fois(intro) * x == total]
    r2, = [x for x in range(moins, 500) if x + x - moins + fois(defi) * x == total2]
    return [total - plus, r, r + plus, fois(intro) * r, fois(defi) * r2]


ORACLES = dict(zip(NOUVEAUX, (o_bassin, o_velo, o_musee, o_impression, o_gare, o_defile, o_sachets,
                              o_sol, o_gateaux, o_bijoux, o_lanternes, o_librairie, o_pommes)))


class TestNouveauxProblemes(unittest.TestCase):
    def test_reponses_recalculees_depuis_l_enonce(self):
        for modele, oracle in ORACLES.items():
            for graine in range(TIRAGES):
                ex = generer(modele, graine)
                attendus = [c["attendu"] for c in ex["champs_reponse"]]
                with self.subTest(modele=modele, graine=graine):
                    for a, b in zip(attendus, oracle(*parties(ex)), strict=True):
                        self.assertAlmostEqual(a, b, places=6)
                    self.assertEqual(len(set(attendus)), 5)
                    self.assertGreaterEqual(min(attendus), 2)

    def test_egalites_ecrites_dans_les_corrections(self):
        nb = r"\d+(?:\u00a0\d{3})*(?:,\d+)?"
        egalite = re.compile(rf"(?<![\d,])({nb}(?: [+−×÷] {nb})+) = ({nb})(?:, reste (\d+))?")
        def valeur(t):
            return float(re.sub(r"\s", "", t).replace(",", "."))
        for modele in NOUVEAUX:
            vues = 0
            for graine in range(60):
                for calcul, resultat, reste in egalite.findall(generer(modele, graine)["correction"]):
                    vues += 1
                    with self.subTest(modele=modele, graine=graine, calcul=calcul):
                        if reste:
                            a, b = map(valeur, calcul.split(" ÷ "))
                            self.assertEqual(divmod(a, b), (valeur(resultat), int(reste)))
                        else:
                            t = re.sub(r"\s", "", calcul).replace(",", ".")
                            t = t.replace("−", "-").replace("×", "*").replace("÷", "/")
                            self.assertRegex(t, r"^[\d.+*/-]+$")
                            self.assertAlmostEqual(eval(t), valeur(resultat), places=6)
            self.assertGreater(vues, 60 * 4, modele)

    def test_textes_et_conventions(self):
        for modele in NOUVEAUX:
            enonces = set()
            for graine in range(TIRAGES):
                ex = generer(modele, graine)
                enonces.add(ex["enonce"])
                texte = ex["enonce"] + ex["correction"]
                with self.subTest(modele=modele, graine=graine):
                    self.assertEqual(ex, generer(modele, graine))
                    self.assertEqual(ex["enonce"].count("**Nouveau défi :**"), 1)
                    self.assertNotRegex(texte, r"(?i)pgcd|ppcm|None|\bnan\b|\bsignée?\b")
                    self.assertNotRegex(texte, r"\d{4}|\d\.\d|\d,\d(?!\d) €|,00|\d - \d|− −| = −")
                    self.assertNotRegex(texte, r"(?<![\d,\u00a0])(?<!\d )1 (?!part\b)[a-zé]+s\b")
                    self.assertEqual(re.findall(r"\*\*Réponse (\d)", ex["correction"]), list("12345"))
                    for ligne in re.findall(r"(?:Diviseurs|Multiples|Bus|Tramway)[^\n]* : ([^\n]*)…", texte):
                        self.assertLessEqual(len(ligne.split(", ")), 9)
                    plan = plan_questions_en_ligne(ex["enonce"], ex["champs_reponse"])
                    self.assertEqual([e[0] for e in plan["etapes"]],
                                     ["question"] * 4 + ["texte", "question"])
                    for c in ex["champs_reponse"]:
                        self.assertTrue(unite_connue(c["unite"]), c["unite"])
            self.assertGreater(len(enonces), TIRAGES * 0.8, modele)

    def test_saisie_avec_unite(self):
        for modele in NOUVEAUX:
            for c in generer(modele, 1)["champs_reponse"]:
                saisie = f'{str(c["attendu"]).replace(".", ",")} {c["unite"]}'
                with self.subTest(modele=modele, saisie=saisie):
                    statut, valeur, _ = analyser_saisie(saisie, c["unite"])
                    self.assertEqual((statut, valeur), ("valide", c["attendu"]))

    def test_types_de_taches_reconnus(self):
        for ex in tirage(3):
            taches = competences_par_question(ex)
            self.assertEqual(sorted(taches), [1, 2, 3, 4, 5], ex["id"])
            if ex["id"] in NOUVEAUX + ("P9-M05",):
                self.assertEqual([taches[i][0] for i in range(1, 6)],
                                 [c["mathicap_competence"] for c in ex["champs_reponse"]])


def tirage(graine, nombre=33, **options):
    etat = random.getstate()
    try:
        random.seed(graine)
        return banque.generer_exercices_priorites(3, nombre, **options)
    finally:
        random.setstate(etat)


class TestReecritures(unittest.TestCase):
    def test_cristaux_un_seul_type_de_mission(self):
        for graine in range(TIRAGES):
            ex = banque.generer_modele_p9_cristaux(seed=graine)
            defi = re.search(r"\*\*Nouveau défi :\*\* (.*)", ex["enonce"])[1]
            nouveaux, stock, _, bonus, equipe, reserve, gain = nombres(defi)
            cout = int(re.search(r"équipement coûte \*\*(\d+)", ex["enonce"])[1])
            k = next(k for k in range(99) if stock + bonus + k * gain - equipe * cout >= reserve)
            with self.subTest(graine=graine):
                self.assertNotIn("rare", ex["enonce"] + ex["correction"])
                self.assertEqual(ex["champs_reponse"][4]["attendu"], k)
                self.assertGreater(nouveaux, 1)

    def test_bibliotheque_un_seul_type_de_colis(self):
        for graine in range(TIRAGES):
            ex = banque.generer_modele_p9_bibliotheque(seed=graine)
            uses, cible, taille = nombres(re.search(r"\*\*Nouveau défi :\*\* (.*)", ex["enonce"])[1])
            final = int(re.search(r"\*\*(\d+) mangas sur les étagères", ex["enonce"])[1])
            pretes = ex["champs_reponse"][1]["attendu"]
            k = next(k for k in range(99) if final + pretes - uses + k * taille >= cible)
            champ = ex["champs_reponse"][4]
            with self.subTest(graine=graine):
                self.assertNotIn("€", ex["enonce"] + ex["correction"])
                self.assertEqual((champ["attendu"], champ["unite"]), (k, "colis"))

    def test_accord_d_un_seul_tirage(self):
        textes = [ex["enonce"] + ex["correction"] for ex in
                  (banque.generer_modele_p9_m22(seed=g) for g in range(TIRAGES))]
        self.assertTrue(any("1 tirage supplémentaire au" in t for t in textes))
        for t in textes:
            self.assertNotRegex(t, r"(?<!\d)1 tirages? supplémentaires")

    def test_ancienne_question_5_encore_reconnue(self):
        ex = banque.generer_modele_p9_bibliotheque(seed=1)
        ex["champs_reponse"][4]["libelle"] = "Coût minimal de commande"
        self.assertEqual(competences_par_question(ex)[5], ["Comparaisons et décisions"])


class TestTirage(unittest.TestCase):
    def test_retraits_et_ajouts(self):
        ids = {ex["id"] for ex in tirage(1)}
        self.assertEqual(len(ids), 33)
        self.assertTrue(set(NOUVEAUX) <= ids)
        self.assertFalse(ids & MODELES_RETIRES)
        self.assertEqual(collections.Counter(map(famille, ids)),
                         {"F1": 4, "F2": 4, "F3": 4, "F5": 4, "F6": 4, "F7": 8, "F8": 1, "F9": 4})

    def test_modeles_retires_encore_generables(self):
        for modele in MODELES_RETIRES:
            nom = "mosaique" if modele == "P9-M10" else f"m{modele[-2:]}"
            ex = getattr(banque, f"generer_modele_p9_{nom}")(seed=1)
            self.assertEqual(ex["id"], modele)
            self.assertEqual(len(competences_par_question(ex)), 5)
            self.assertIn(famille(modele), FAMILLES)

    def test_cibles_meme_raisonnement(self):
        banque_n9 = tirage(5)
        for source in banque_n9:
            cibles = modeles_cibles(source, ETAPE_FINALE, banque_n9)
            with self.subTest(source=source["id"]):
                self.assertEqual(len({c["id"] for c in cibles} - {source["id"]}), 3)
                if famille(source["id"]) != "F8":  # un seul modèle, le championnat
                    self.assertEqual({famille(c["id"]) for c in cibles}, {famille(source["id"])})

    def test_moins_de_choix_d_offres(self):
        ids = [ex["id"] for ex in tirage(2)]
        offres = {i for i in ids if famille(i) in ("F3", "F7", "F8")} | {"P8-M05", "P8-M06"}
        rng = random.Random(9)
        total = 0
        for _ in range(4000):
            total += len(set(choisir_varie(rng.sample(ids, 33), 5, cle=lambda m: m)) & offres)
        self.assertLess(total / 4000, 2.5)  # 4,3 avant le 25/12/2026


class TestRetouchesDuTestDAmor(unittest.TestCase):
    """Retouches demandées après le test Streamlit du 25/12/2026."""

    def test_spectacle_defi_rempli_et_espaces(self):
        for graine in range(60):
            for modele in ("p9_m12", "p9_m14"):
                ex = getattr(banque, f"generer_modele_{modele}")(seed=graine)
                self.assertNotRegex(ex["correction"], r"\)[+=×÷−]|[+=×÷−][\d(]")
                if modele == "p9_m12":
                    self.assertRegex(ex["enonce"], r"\*\*Nouveau défi :\*\* le collège prévoit de vendre "
                                                   r"exactement \d+ billets adultes")
                    self.assertEqual(ex["enonce"].count("**Nouveau défi :**"), 1)
                    self.assertIn("\n\n5. Combien de billets supplémentaires", ex["enonce"])

    def test_aucun_nouveau_defi_vide(self):
        for graine in range(8):
            random.seed(graine)
            for ex in banque.generer_exercices_priorites(3, 33):
                self.assertNotRegex(ex["enonce"], r"Nouveau défi\s*:\s*\*\*\s*\n", ex["id"])
                if ex["id"] in banque._N9_DEFIS_Q5:
                    self.assertEqual(ex["enonce"].count("**Nouveau défi :**"), 1)
                    self.assertEqual(len(re.findall(r"(?m)^[1-5]\. ", ex["enonce"])), 5)

    def test_velo_retard_different_de_la_duree_ensemble(self):
        for graine in range(300):
            ex = banque.generer_modele_p9_m27(seed=graine)
            a, b = re.search(r"Depuis le départ de Lina : (\d+) \+ (\d+) =", ex["correction"]).groups()
            self.assertNotEqual(a, b, graine)

    def test_cosplay_defi_sans_repetition(self):
        for graine in range(20):
            enonce = banque.generer_modele_p9_m18(seed=graine)["enonce"]
            self.assertIn("**Nouveau défi :** le fournisseur B ne dispose que de quatre paquets.", enonce)
            self.assertNotIn("nouveau défi seulement", enonce)

    def test_aventure_un_seul_coffre_au_singulier(self):
        vus = set()
        for graine in range(80):
            ex = banque.generer_modele_p8_jeu_video(seed=graine)
            defi = re.search(r"\*\*Nouveau défi :\*\* (.*)", ex["enonce"])[1]
            nombre = int(re.search(r"trouve (\d+) coffre", defi)[1])
            vus.add(nombre)
            if nombre == 1:
                self.assertRegex(defi, r"1 coffre supplémentaire de \d+ pièces, qu’il doit obligatoirement ouvrir\.")
                self.assertNotIn("coffres", defi)
            else:
                self.assertIn("coffres supplémentaires de", defi)
        self.assertEqual(vus, {1, 2, 3})

    def test_reponse_reprise_citee_avec_sa_valeur(self):
        """« 354 kg (réponse 1) : 354 ÷ 6 = 59 kg » : le renvoi suit la valeur de cette réponse."""
        for modele in ("p9_m38", "p8_jeu_video", "p9_cristaux"):
            for graine in range(40):
                ex = getattr(banque, f"generer_modele_{modele}")(seed=graine)
                texte = re.sub(r"(?<=\d)[ \u202f\xa0](?=\d{3})", "", ex["correction"])
                renvois = re.findall(r"(\d+) \w+ \(réponse (\d)\)", texte)
                self.assertTrue(renvois)
                for valeur, numero in renvois:
                    self.assertEqual(int(valeur), ex["champs_reponse"][int(numero) - 1]["attendu"], (modele, graine))

    def test_journal_reponse_4_calcule_chaque_imprimante(self):
        for graine in range(60):
            ex = banque.generer_modele_p9_m29(seed=graine)
            r4 = ex["correction"].split("**Réponse 4")[1].split("**Réponse 5")[0].replace("\u202f", "").replace("\xa0", "")
            a, b, c = re.search(r"Différence : (\d+) − (\d+) = (\d+) pages", re.sub(r"(?<=\d) (?=\d{3})", "", r4)).groups()
            self.assertEqual(int(a) - int(b), int(c))
            self.assertEqual(int(c), ex["champs_reponse"][3]["attendu"])


if __name__ == "__main__":
    unittest.main()
