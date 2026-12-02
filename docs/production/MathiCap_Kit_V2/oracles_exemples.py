"""Contre-calcul depuis l'énoncé, sans lire les attendus ni le corrigé."""
import re
from decimal import Decimal

def _transport(x):
    en=x['enonce']; d=int(re.search(r'se trouve à (\d+) km',en)[1]); detour=int(re.search(r'détour ajoute (\d+) km',en)[1]); km=2*d+detour
    tarif=re.findall(r'Frais fixes : (\d+) €\s*;\s*- Prix par kilomètre parcouru : (\d+) €',en)
    if len(tarif)!=2:raise ValueError('Deux tarifs nécessaires')
    a,b=[int(f)+km*int(p) for f,p in tarif]
    h=re.search(r"l[’']entreprise ([AB]) augmente ses frais fixes de (\d+) €",en,re.I);which,amt=h[1],int(h[2]); aa=a+amt*(which=='A');bb=b+amt*(which=='B');return km,a,b,aa,bb

def transport(x):
    km,a,b,aa,bb=_transport(x)
    if a==b or aa==bb:raise ValueError('égalité inattendue')
    return {1:km,2:a,3:b,4:'A' if a<b else 'B',5:abs(aa-bb)}

def choix_transport_apres_hausse(x):
    _,_,_,a,b=_transport(x);return 'A' if a<b else 'B' if b<a else 'égalité'

def photos(x):
    en=x['enonce'];n=int(re.search(r'imprimer (\d+) photos',en)[1]);p=re.findall(r'(\d+) € de frais fixes ;\s*- ([\d,]+) € par photo',en)
    if len(p)!=2:raise ValueError('deux offres attendues')
    a,b=[Decimal(f)+n*Decimal(t.replace(',','.')) for f,t in p]
    if abs(a-b)<Decimal('1.50'):raise ValueError('écart minimal non respecté')
    return {1:float(a),2:float(b),3:'A' if a<b else 'B',4:float(abs(a-b))}

def carnets(x):
    en=x['enonce'];n=int(re.search(r'pour (\d+) participants',en)[1])*2;u=int(re.search(r"billet à l'unité coûte (\d+) €",en)[1]);p=int(re.search(r'carnet de 10 billets coûte (\d+) €',en)[1]);q,r=divmod(n,10)
    if not p<10*u or r==0:raise ValueError('hypothèses carnets non respectées')
    vals=[k*p+max(0,n-10*k)*u for k in range(q+2)];a=n*u;b=(q+1)*p;c=q*p+r*u
    if b==c or min(vals)!=min(b,c):raise ValueError('optimum/égalité incohérent')
    return {1:a,2:b,3:c,4:'B' if b<c else 'C'}

def exemple_devis(x):
    en=x['enonce'];n=int(re.search(r'acheter (\d+) cahiers',en)[1]);tarifs=re.findall(r'Offre [AB] : (\d+) € par cahier et (\d+) € de livraison',en)
    if len(tarifs)!=2:raise ValueError('deux tarifs requis')
    a,b=[int(p)*n+int(f) for p,f in tarifs]
    if a==b:raise ValueError('égalité')
    return {1:a,2:b,3:'A' if a<b else 'B',4:abs(a-b)}
