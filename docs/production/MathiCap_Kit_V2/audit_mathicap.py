#!/usr/bin/env python3
"""Audit hors ligne, Python standard. Exécuter uniquement sur du code de confiance."""
import argparse, ast, collections, csv, hashlib, importlib.util, inspect, json, math, pathlib, random, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed

def load(path, name):
    p=pathlib.Path(path).resolve(); sys.path.insert(0,str(p.parent))
    spec=importlib.util.spec_from_file_location(name,p); m=importlib.util.module_from_spec(spec); sys.modules[name]=m; spec.loader.exec_module(m); return m

def gen(bank, model, seed):
    f=getattr(bank,model['fonction']); random.seed(seed)
    return f(seed=seed) if 'seed' in inspect.signature(f).parameters else f()

def check(x,m):
    errors=[]; n=4 if m['niveau']==7 else 5
    def expect(ok,msg):
        if not ok: errors.append(msg)
    expect(x.get('id')==m['id'],'identifiant inattendu')
    en=x.get('enonce',''); co=x.get('correction',''); cs=x.get('champs_reponse',[])
    expect(isinstance(en,str) and bool(en.strip()) and isinstance(co,str) and bool(co.strip()) and bool(x.get('titre')),'texte/titre manquant')
    expect(len(cs)==n and [c.get('question') for c in cs]==list(range(1,n+1)),'nombre ou ordre des champs')
    expect(len({c.get('id') for c in cs})==len(cs) and all(c.get('id') for c in cs),'identifiants de champs')
    for c in cs:
        v=c.get('attendu'); t=c.get('type')
        expect(bool(c.get('libelle')),'libellé absent')
        if t=='nombre': expect(type(v) in (int,float) and math.isfinite(v),'nombre non fini ou invalide')
        elif t=='choix':
            opts=c.get('options',[]); expect(isinstance(opts,list) and len(opts)>=2 and len(set(opts))==len(opts) and v in opts,'choix invalide')
        else: errors.append('type de réponse non pris en charge')
    q=en.split('**Questions**',1)[-1]; qs=list(re.finditer(r'^\s*(\d+)\.\s+\S',q,re.M))
    expect('**Questions**' in en and [int(z[1]) for z in qs]==list(range(1,n+1)),'numérotation des questions')
    # Guide V2, règle 0.2 : aucun « signé/signée » dans les questions
    # (« écart signé », « différence signée », « solde signé »…).
    expect(not re.search(r'\bsign(?:é|ée|és|ées)\b|\b(?:soustrais|divise|multiplie|additionne)\b',q,re.I),'consigne opératoire ou signée')
    markers=list(re.finditer(r'\*\*Nouveau défi\s*:\*\*',en,re.I)); required=m.get('defi_obligatoire',m['niveau']==9)
    expect(len(markers)<=1 and (not required or len(markers)==1),'nombre de nouveaux défis')
    if markers:
        qmark=list(re.finditer(r'^\s*(\d+)\.\s+\S',en,re.M))
        last={int(z[1]):z.start() for z in qmark}
        expect(n==5 and last.get(4,10**9)<markers[0].start()<last.get(5,-1),'position du nouveau défi')
    expect(not re.search(r'\*\*Réponses attendues|\*\*Méthode et calculs détaillés',co,re.I),'double bloc de correction')
    expect(re.findall(r'^\*\*Réponse\s+(\d+)\b',co,re.M)==[str(i) for i in range(1,n+1)],'sections R1–Rn')
    if m.get('titre_correction_obligatoire',False): expect(co.startswith('**Réponses détaillées**'),'titre de correction')
    return errors

def worker(a,m):
    bank=load(a.bank,'bank_audit'); old=load(a.baseline,'bank_old') if a.baseline and m.get('inchange',True) else None
    oracle=load(a.oracle,'audit_oracles') if a.oracle else None
    independent=getattr(oracle,m.get('oracle',''),None) if oracle and m.get('oracle') else None
    observer=getattr(oracle,m.get('observateur',''),None) if oracle and m.get('observateur') else None
    r=dict(id=m['id'],niveau=m['niveau'],fonction=m['fonction'],tentatives=a.draws,termines=0,conformes=0,champs_structure=0,reponses_recalculees=0,comparaisons=0,variantes=0,erreurs={},exemples=[],alertes=[],choix={})
    errors=collections.Counter(); counts=collections.Counter()
    def issue(msg,seed):
        errors[msg]+=1
        if len(r['exemples'])<20:r['exemples'].append({'seed':seed,'motif':msg})
    if m.get('oracle') and not callable(independent):issue('oracle déclaré introuvable',None)
    if a.require_oracles and not callable(independent):issue('oracle indépendant absent',None)
    if m.get('observateur') and not callable(observer):issue('observateur déclaré introuvable',None)
    for seed in range(a.start,a.start+a.draws):
        try:
            x=gen(bank,m,seed); r['termines']+=1
            problems=check(x,m);r['champs_structure']+=len(x.get('champs_reponse',[]))
            if seed<a.start+a.determinism and x!=gen(bank,m,seed):problems.append('graine non reproductible')
            if callable(independent):
                # Oracle : dict question -> valeur calculée indépendamment ; jamais relire attendu.
                vals=independent({k:x[k] for k in ('id','titre','enonce')}); champs={c['question']:c['attendu'] for c in x['champs_reponse']}
                if set(vals)!=set(champs):problems.append('couverture oracle incomplète')
                for q,v in vals.items():
                    if q not in champs:continue
                    r['reponses_recalculees']+=1; w=champs[q]
                    equal=(type(v) in (int,float) and type(w) in (int,float) and math.isclose(v,w,rel_tol=0,abs_tol=m.get('tolerance',1e-9))) if type(v) in (int,float) else v==w
                    if not equal:problems.append(f'R{q}: oracle différent de attendu')
            if m.get('binaire'):
                if callable(observer): val=observer({k:x[k] for k in ('id','titre','enonce')})
                elif 'question_choix' in m:val=next(c['attendu'] for c in x['champs_reponse'] if c['question']==m['question_choix'])
                else: val=x.get('mathicap_equilibre_choix',{}).get('choix')
                if val not in m['binaire']:problems.append('issue binaire invalide/égalité')
                else:counts[val]+=1
            if old and seed<a.start+a.compare:
                r['comparaisons']+=1
                if x!=gen(old,m,seed):problems.append('non-régression : différence sur modèle déclaré inchangé')
            if seed<a.start+a.variants:
                # Même générateur, autre graine ; contrôle de la diversité (pas de simulation Supabase).
                other=None
                for step in range(1,11):
                    y=gen(bank,m,seed+step*1000003)
                    if y['enonce'].strip()!=x['enonce'].strip():other=y;break
                if other is None:problems.append('variante distincte introuvable')
                else:
                    r['variantes']+=1;problems.extend('variante : '+e for e in check(other,m))
            if problems:
                for p in set(problems):issue(p,seed)
            else:r['conformes']+=1
        except Exception as e:issue(type(e).__name__+': '+str(e)[:250],seed)
    if m.get('binaire'):
        if sum(counts.values())>=1000:
            for k in m['binaire']:
                if not 0.45<=counts[k]/sum(counts.values())<=0.55:r['alertes'].append('Répartition à examiner : '+str(k))
        else:r['alertes'].append('Échantillon binaire inférieur à 1 000 : équilibre non conclu')
    r['erreurs']=dict(errors);r['choix']=dict(counts);return r

def integration(a,manifest):
    bank=load(a.bank,'bank_integration'); models=manifest['modeles']; selector=getattr(bank,manifest['selecteur']); r={'banques':0,'series':0,'erreurs':[],'repetitions_evitables':0}
    for n in sorted({m['niveau'] for m in models}):
        expected={m['id'] for m in models if m['niveau']==n}; cap=len(expected); size=min(a.series_size,cap); hist=[]
        for seed in range(a.series):
            try:
                random.seed(seed); xs=selector(n-6,cap,historique_modeles=[]); ids=[x['id'] for x in xs]
                if len(ids)!=cap or set(ids)!=expected:raise ValueError('inventaire du sélecteur incorrect')
                for x in xs:
                    if 'mathicap_niveau_pedagogique' in x and x['mathicap_niveau_pedagogique']!=n:raise ValueError('niveau retourné par le sélecteur incorrect : '+x['id'])
                r['banques']+=1
                ys=selector(n-6,size,historique_modeles=[x for h in hist[::-1] for x in h]); ids=[x['id'] for x in ys]
                if len(ids)!=size or len(set(ids))!=size or not set(ids)<=expected:raise ValueError('série invalide')
                recent={x for h in hist[-3:] for x in h}; unavoidable=max(0,size-len(expected-recent)); excess=max(0,len(set(ids)&recent)-unavoidable)
                r['repetitions_evitables']+=excess;hist.append(ids);r['series']+=1
            except Exception as e:r['erreurs'].append({'niveau':n,'seed':seed,'motif':str(e)})
    return r

def app_check(path,manifest):
    tree=ast.parse(pathlib.Path(path).read_text(encoding='utf-8')); reg=manifest.get('registre_app','_MC_SIM_MODELES'); mapping=None
    for node in tree.body:
        if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id==reg for t in node.targets):mapping=ast.literal_eval(node.value);break
    if not isinstance(mapping,dict):return {'erreurs':['registre littéral introuvable ; fournir un adaptateur pour une architecture différente']}
    errors=[m['id']+': correspondance absente ou incorrecte' for m in manifest['modeles'] if mapping.get(m['id'])!=m['fonction']]
    return {'modeles_controles':len(manifest['modeles']),'erreurs':errors}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--bank',required=True);p.add_argument('--manifest',required=True);p.add_argument('--app');p.add_argument('--oracle');p.add_argument('--baseline');p.add_argument('--require-oracles',action='store_true');p.add_argument('--draws',type=int,default=30);p.add_argument('--start',type=int,default=0);p.add_argument('--determinism',type=int,default=3);p.add_argument('--compare',type=int,default=30);p.add_argument('--variants',type=int,default=10);p.add_argument('--series',type=int,default=3);p.add_argument('--series-size',type=int,default=5);p.add_argument('--timeout',type=int,default=120);p.add_argument('--jobs',type=int,default=1,help='nombre de processus de modèle en parallèle');p.add_argument('--out',default='audit_resultats');p.add_argument('--worker',type=int);a=p.parse_args()
    manifest=json.loads(pathlib.Path(a.manifest).read_text(encoding='utf-8'));models=manifest['modeles']; ids=[m['id'] for m in models]
    if not models or len(set(ids))!=len(ids) or any(m['niveau'] not in (7,8,9) for m in models):p.error('inventaire invalide')
    if a.draws<1 or a.timeout<1 or a.jobs<1 or a.series<0 or a.series_size<1 or min(a.determinism,a.compare,a.variants)<0:p.error('paramètres invalides')
    if a.worker is not None:
        print(json.dumps(integration(a,manifest) if a.worker==-1 else worker(a,models[a.worker]),ensure_ascii=False));return 0
    out=pathlib.Path(a.out);out.mkdir(parents=True,exist_ok=True)
    report={'banque_sha256':hashlib.sha256(pathlib.Path(a.bank).read_bytes()).hexdigest(),'manifest_sha256':hashlib.sha256(pathlib.Path(a.manifest).read_bytes()).hexdigest(),'configuration':vars(a),'modeles':[],'integration':None,'registre_app':None,'limites':['Contrôle structurel ≠ preuve mathématique.','Oracle indépendant uniquement pour les modèles explicitement munis d’un oracle.','La variante directe ne teste pas le bouton Streamlit ni Supabase.','Le test de registre ne teste pas les conditions d’affichage ou la reprise.']}
    def run(i):
        proc=subprocess.run([sys.executable,str(pathlib.Path(__file__).resolve()),*sys.argv[1:],'--worker',str(i)],capture_output=True,text=True,encoding='utf-8',timeout=a.timeout)
        if proc.returncode:raise RuntimeError(proc.stderr[-1500:])
        return json.loads(proc.stdout)
    def save(): (out/'rapport.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    finished={}
    with ThreadPoolExecutor(max_workers=a.jobs) as pool:
        futures={pool.submit(run,i):i for i in range(len(models))}
        for future in as_completed(futures):
            i=futures[future];m=models[i]
            try:r=future.result()
            except Exception as e:r={'id':m['id'],'niveau':m['niveau'],'fonction':m['fonction'],'tentatives':a.draws,'termines':0,'conformes':0,'erreurs':{'worker interrompu: '+str(e)[:250]:1}}
            finished[i]=r;report['modeles']=[finished[j] for j in sorted(finished)];save();print(m['id'],r['conformes'],'/',a.draws,flush=True)
    if a.series:
        try:report['integration']=run(-1)
        except Exception as e:report['integration']={'erreurs':['interruption : '+str(e)[:250]]}
    if a.app:
        try:report['registre_app']=app_check(a.app,manifest)
        except Exception as e:report['registre_app']={'erreurs':[str(e)]}
    report['totaux']={k:sum(r.get(k,0) for r in report['modeles']) for k in ('tentatives','termines','conformes','champs_structure','reponses_recalculees','comparaisons','variantes')}
    report['totaux']['modeles_en_erreur']=sum(bool(r['erreurs']) for r in report['modeles']); integ=report['integration'] or {}; app=report['registre_app'] or {}; report['statut']='ECHEC' if report['totaux']['modeles_en_erreur'] or integ.get('erreurs') or integ.get('repetitions_evitables') or app.get('erreurs') else 'CONTROLES_EXECUTES_OK'
    save();keys=['id','niveau','fonction','tentatives','termines','conformes','champs_structure','reponses_recalculees','comparaisons','variantes','choix','erreurs','alertes','exemples']
    with (out/'modeles.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=keys,delimiter=';');w.writeheader();w.writerows([{k:json.dumps(r[k],ensure_ascii=False) if isinstance(r.get(k),(list,dict)) else r.get(k,'') for k in keys} for r in report['modeles']])
    print(report['statut'],report['totaux']);return int(report['statut']=='ECHEC')
if __name__=='__main__':raise SystemExit(main())
