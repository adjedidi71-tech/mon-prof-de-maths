#!/usr/bin/env python3
"""Prépare un lot anonyme à partir de trois graines choisies par modèle.
La phase A ne contient ni attendus, ni niveau attribué, ni identifiants historiques.
"""
import argparse, csv, hashlib, json, pathlib
from audit_mathicap import load,gen,check

def write_csv(path,columns,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=columns,delimiter=';');w.writeheader();w.writerows(rows)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--bank',required=True);p.add_argument('--manifest',required=True);p.add_argument('--spec',required=True);p.add_argument('--out',required=True);a=p.parse_args()
    root=pathlib.Path(a.out);root.mkdir(parents=True,exist_ok=False)
    manifest=json.loads(pathlib.Path(a.manifest).read_text());spec=json.loads(pathlib.Path(a.spec).read_text());bank=load(a.bank,'bank_export');models={m['id']:m for m in manifest['modeles']};lot=spec['lot'];prefix=spec.get('prefixe','MC');start=spec.get('premier_code',1)
    if len({m['id'] for m in spec['modeles']})!=len(spec['modeles']):raise ValueError('Modèle dupliqué dans le lot')
    if not spec['modeles']:raise ValueError('Lot vide')
    docs_a=[f'# {lot} — Phase A : énoncés seuls'];docs_b=[f'# {lot} — Phase B : corrigés'];mapping=[];rows=[];summary=[]
    for i,item in enumerate(spec['modeles'],start):
        m=models[item['id']];seeds=item['graines'];code=f'{prefix}{i:03d}';seen=set();summary.append({'lot':lot,'code':code})
        if len(seeds)!=3 or len(set(seeds))!=3:raise ValueError(f'{code} : trois graines distinctes nécessaires')
        for j,seed in enumerate(seeds,1):
            x=gen(bank,m,seed);errors=check(x,m)
            if errors:raise ValueError(f'{code} T{j}: {errors}')
            if x['enonce'].strip() in seen:raise ValueError(f'{code}: tirages identiques')
            seen.add(x['enonce'].strip());t=f'T{j}';rows.append({'lot':lot,'code':code,'tirage':t,'nb_questions':len(x['champs_reponse'])})
            docs_a.extend([f'## {code} — {t}',x['enonce']]);docs_b.extend([f'## {code} — {t}',x['enonce'],'### Valeurs évaluées', '\n'.join(f"- R{c['question']} : {c['attendu']} {c.get('unite','')}".rstrip() for c in x['champs_reponse']),x['correction']])
            mapping.append({'lot':lot,'code':code,'tirage':t,'id':m['id'],'niveau':m['niveau'],'fonction':m['fonction'],'seed':seed,'sha256_exercice':hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True).encode()).hexdigest()})
    for name in ('PHASE_A','PHASE_B','ORGANISATEUR'): (root/name).mkdir()
    (root/'PHASE_A'/'ENONCES.md').write_text('\n\n'.join(docs_a),encoding='utf-8');(root/'PHASE_B'/'CORRIGES.md').write_text('\n\n'.join(docs_b),encoding='utf-8')
    base=['lot','code','tirage','nb_questions'];a_cols=base+[f'R{i}' for i in range(1,6)]+[f'preuve_R{i}' for i in range(1,6)]+['gravite','question_anomalie','anomalie','preuve_anomalie','limites'];b_cols=base+[f'concordance_R{i}' for i in range(1,6)]+['gravite','question_anomalie','anomalie','preuve','proposition','limites']
    write_csv(root/'PHASE_A'/'GRILLE_A.csv',a_cols,rows);write_csv(root/'PHASE_B'/'GRILLE_B.csv',b_cols,rows)
    write_csv(root/'PHASE_A'/'SYNTHESE_A.csv',['lot','code','P','S','C','D','E','B_G_X','niveau_propose','justification','variation_difficulte','limites'],summary)
    write_csv(root/'ORGANISATEUR'/'CORRESPONDANCE_PRIVEE.csv',list(mapping[0]),mapping)
    (root/'ORGANISATEUR'/'VERSION.json').write_text(json.dumps({'lot':lot,'sha256_banque':hashlib.sha256(pathlib.Path(a.bank).read_bytes()).hexdigest(),'nb_modeles':len(summary),'nb_tirages':len(rows),'spec':spec},ensure_ascii=False,indent=2),encoding='utf-8')
    print(len(summary),'modèles ;',len(rows),'tirages. Transmettre uniquement le dossier de la phase concernée, après relecture.')
if __name__=='__main__':main()
