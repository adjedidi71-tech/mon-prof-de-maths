"""Démonstrateur hors production : registre commun + générateur + format partagé."""
from dataclasses import dataclass
import random

@dataclass(frozen=True)
class Modele:
    id: str
    niveau: int
    fonction: object

def nombre(q, libelle, attendu, unite):
    return dict(id=f'r{q}',question=q,libelle=libelle,type='nombre',attendu=attendu,unite=unite)

def choix(q,libelle,attendu,options):
    return dict(id=f'r{q}',question=q,libelle=libelle,type='choix',attendu=attendu,options=list(options))

def presenter(mid,titre,niveau,intro,questions,champs,details,defi=None):
    n=4 if niveau==7 else 5
    if not len(questions)==len(champs)==len(details)==n:raise ValueError('Structure incohérente')
    if niveau==9 and not defi:raise ValueError('N9 : défi obligatoire')
    lignes=[]
    for i,question in enumerate(questions,1):
        if i==5 and defi:lignes.append('**Nouveau défi :** '+defi)
        lignes.append(f'{i}. {question}')
    cor='**Réponses détaillées**\n\n'+'\n\n'.join(f'**Réponse {i} — {c["libelle"]}**\n\n{d}' for i,(c,d) in enumerate(zip(champs,details),1))
    return dict(id=mid,titre=titre,enonce=f'**{titre}**\n\n{intro}\n\n**Questions**\n\n'+'\n\n'.join(lignes),correction=cor,champs_reponse=champs,reponse_attendue=None,mathicap_niveau_pedagogique=niveau)

def generer_devis(seed=None):
    rng=random.Random(seed if seed is not None else random.randrange(2**31));n=rng.randint(10,30);p=rng.randint(2,5);f=rng.randint(4,12);delta=rng.randint(1,5)
    offres=[(p,f),(p,f+delta)]; cible=rng.choice(('A','B'))
    if cible=='B':offres.reverse()
    (pa,fa),(pb,fb)=offres;a=n*pa+fa;b=n*pb+fb;g='A' if a<b else 'B';gap=abs(a-b)
    return presenter('DEMO-N7-01','Les cahiers du club',7,f'Le club souhaite acheter {n} cahiers identiques.\n\nOffre A : {pa} € par cahier et {fa} € de livraison.\n\nOffre B : {pb} € par cahier et {fb} € de livraison.',
        ['Quel est le prix total avec l’offre A ?','Quel est le prix total avec l’offre B ?','Quelle offre est la moins chère : A ou B ?','Quelle économie le club réalise-t-il en choisissant la moins chère ?'],
        [nombre(1,'Prix A',a,'€'),nombre(2,'Prix B',b,'€'),choix(3,'Offre la moins chère',g,['A','B']),nombre(4,'Économie',gap,'€')],
        [f'{n} × {pa} + {fa} = {a} €.',f'{n} × {pb} + {fb} = {b} €.',f'{min(a,b)} € est inférieur à {max(a,b)} €. L’offre {g} est la moins chère.',f'{max(a,b)} − {min(a,b)} = {gap} €.'])

REGISTRE=(Modele('DEMO-N7-01',7,generer_devis),)
MODELES={m.id:m for m in REGISTRE}
if len(MODELES)!=len(REGISTRE):raise ValueError('ID en double')

def selectionner(difficulte,nombre=1,historique_modeles=None):
    disponibles=[m for m in REGISTRE if m.niveau==difficulte+6]
    if type(nombre)!=int or not 1<=nombre<=len(disponibles):raise ValueError('nombre hors capacité')
    hist={}
    for pos,mid in enumerate(historique_modeles or []):hist.setdefault(mid,pos)
    random.shuffle(disponibles);disponibles.sort(key=lambda m:hist.get(m.id,len(hist)+len(historique_modeles or [])+1),reverse=True)
    return [m.fonction(seed=random.randrange(2**31)) for m in disponibles[:nombre]]

def similaire(mid,niveau,enonces_a_eviter,seed=None):
    m=MODELES.get(mid)
    if m is None or m.niveau!=niveau:return None
    rng=random.Random(seed);seen={s.strip() for s in enonces_a_eviter}
    for _ in range(10):
        ex=m.fonction(seed=rng.randrange(2**31))
        if ex['enonce'].strip() not in seen:return ex
    return None
