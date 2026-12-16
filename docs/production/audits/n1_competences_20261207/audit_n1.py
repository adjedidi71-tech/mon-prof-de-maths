# Audit N1 par compétence (7/12/2026). Lancer depuis la racine du dépôt : python docs/production/audits/n1_competences_20261207/audit_n1.py
import random, sys, collections
sys.path.insert(0, '.')
import banque_n1_competences as n1
from test_n1_competences_20261207 import oracle_texte, CALCULS
from test_lot1_n1_n6_priorites_20261202 import evaluer
lignes = ["| Compétence | Gabarit | Énoncés différents | Réponse min | Réponse max | Écarts oracle |", "| --- | --- | --- | --- | --- | --- |"]
for code, c in n1.COMPETENCES_N1.items():
    for ident, g in c["gabarits"].items():
        vus, vals, ecarts = set(), [], 0
        for i in range(1000):
            random.seed(i)
            e, v, corr = g(i % 4)
            vus.add(e)
            ref = evaluer(e) if code in CALCULS else oracle_texte(e)
            if (abs(ref - v) > 1e-9 if code in CALCULS else ref != v): ecarts += 1
            vals.append(v[0] if isinstance(v, tuple) else v)
        lignes.append(f"| {code} | {ident} | {len(vus)} | {min(vals)} | {max(vals)} | {ecarts} |")
print("\n".join(lignes))
